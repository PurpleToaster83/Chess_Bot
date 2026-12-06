import chess

# Search settings
future_turns = 4       # how many plies (half-moves) minimax looks ahead before evaluating
max_quiesce_depth = 8  # extra plies quiescence search may go past future_turns
gamma = 0.8            # discount applied per ply to checkmate scores, so faster mates score higher

# Material values in centipawns (1 pawn = 100). The king has no material value
# because it can never be captured.
piece_vals = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# Piece-square tables: a positional bonus (in centipawns) for a piece standing on each square.
# Each table is written from White's point of view with rank 8 on the top row and rank 1 on
# the bottom row, so it reads like a board diagram. heuristic() mirrors the square for White
# and uses it directly for Black so that both sides read the table correctly.
# Values are from the "Simplified Evaluation Function" on the Chess Programming Wiki.

# Pawns: push central pawns and reward pawns close to promotion
PAWN_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5,  5, 10, 25, 25, 10,  5,  5,
    0,  0,  0, 20, 20,  0,  0,  0,
    5, -5,-10,  0,  0,-10, -5,  5,
    5, 10, 10,-20,-20, 10, 10,  5,
    0,  0,  0,  0,  0,  0,  0,  0
]
# Knights: strong in the center, weak on the edges and in the corners
KNIGHT_TABLE = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50
]
# Bishops: avoid corners and edges, favor long diagonals
BISHOP_TABLE = [
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -20,-10,-10,-10,-10,-10,-10,-20
]
# Rooks: reward the 7th rank and central files on the back rank
ROOK_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    5, 10, 10, 10, 10, 10, 10,  5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    0,  0,  0,  5,  5,  0,  0,  0
]
# Queen: mild preference for the center, avoid corners
QUEEN_TABLE = [
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5,  5,  5,  5,  0,-10,
    -5,  0,  5,  5,  5,  5,  0, -5,
    0,  0,  5,  5,  5,  5,  0, -5,
    -10,  5,  5,  5,  5,  5,  0,-10,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
]
# King (middlegame): stay on the back rank behind pawns, preferably castled
KING_TABLE = [
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -10,-20,-20,-20,-20,-20,-20,-10,
    20, 20,  0,  0,  0,  0, 20, 20,
    20, 30, 10,  0,  0, 10, 30, 20
]
TABLES = {
    chess.PAWN: PAWN_TABLE,
    chess.KNIGHT: KNIGHT_TABLE,
    chess.BISHOP: BISHOP_TABLE,
    chess.ROOK: ROOK_TABLE,
    chess.QUEEN: QUEEN_TABLE,
    chess.KING: KING_TABLE
}

# Shorthand for the two sides, used by runner.py
W = chess.WHITE
B = chess.BLACK

def initial_state():
    """
    Returns a board set up in the standard starting position.
    """
    return chess.Board()

def player(board):
    """
    Returns the side to move: chess.WHITE (True) or chess.BLACK (False).
    """
    return board.turn

def capture_value(board, move):
    """
    Ranks a capture for move ordering, using MVV-LVA (most valuable victim,
    least valuable attacker). Taking a queen ranks above taking a rook, and
    among captures of the same piece, capturing with a pawn ranks above
    capturing with a queen, because a cheap attacker risks less if it's recaptured.
    """
    victim = board.piece_at(move.to_square)
    # En passant is the only capture where the target square is empty; the victim is a pawn
    victim_value = piece_vals[victim.piece_type] if victim else piece_vals[chess.PAWN]
    attacker_value = piece_vals[board.piece_at(move.from_square).piece_type]
    # Multiply the victim's value so it always outweighs the attacker's value
    return 10 * victim_value - attacker_value

def capture_moves(board):
    """
    Returns the legal captures, best first by capture_value().
    Used by quiescence search.
    """
    captures = [m for m in board.legal_moves if board.is_capture(m)]
    captures.sort(key=lambda m: capture_value(board, m), reverse=True)
    return captures

def actions(board):
    """
    Returns a list of all legal moves: captures first (best first by
    capture_value()), then all other moves.
    Searching the most promising moves first lets alpha-beta prune more of the tree.
    """
    quiet = [m for m in board.legal_moves if not board.is_capture(m)]
    return capture_moves(board) + quiet

def winner(board):
    """
    Returns chess.WHITE or chess.BLACK if that side won, or None for a draw.
    Only call this on a finished game.
    """
    return board.outcome(claim_draw=True).winner

def terminal(board):
    """
    Returns True if the game is over (checkmate, stalemate, or another draw).
    claim_draw=True also ends the game on threefold repetition and the 50-move rule.
    Used by runner.py and at the root of the search. Inside the search,
    search_score() is used instead because it's faster.
    """
    return board.is_game_over(claim_draw=True)

def utility(winner, depth):
    """
    Returns the score of a finished game from White's point of view, given the
    winner (chess.WHITE, chess.BLACK, or None for a draw):
    a large positive number if White won, a large negative number if Black won, 0 for a draw.
    The score shrinks by gamma for each ply of depth, so the bot prefers faster mates
    and delays being mated as long as possible.
    """
    if winner == chess.WHITE:
        return pow(10, 10) * pow(gamma, depth)
    elif winner == chess.BLACK:
        return -1 * pow(10, 10) * pow(gamma, depth)
    else:
        return 0

def search_score(board, depth):
    """
    Returns the score if the game is over at this point in the search, or None if
    it isn't. Checks checkmate, stalemate, insufficient material, and draws.

    The board keeps its full move history during the search, so repetitions can
    be detected. A position that has already occurred once (in the game or
    earlier in the search line) is scored as a draw. Engines commonly do this,
    since if repeating the position once is good for a side, it can keep
    repeating it. This makes the bot avoid repetitions when it's ahead and look
    for them when it's behind.
    """
    # Checkmate, stalemate, insufficient material, fivefold repetition, 75-move rule
    outcome = board.outcome()
    if outcome is not None:
        return utility(outcome.winner, depth)
    # Repetition, or 50-move rule (halfmove_clock counts plies since the last capture or pawn move)
    if board.is_repetition(2) or board.halfmove_clock >= 100:
        return 0
    return None

def heuristic(board):
    """
    Estimates how good a position is for White, in centipawns.
    Positive favors White, negative favors Black.
    The score is material balance plus piece-square table bonuses.
    """
    score = 0
    for square, piece in board.piece_map().items():
        table = TABLES[piece.piece_type]
        # Each piece is worth its material value plus its piece-square bonus.
        # python-chess numbers squares from a1 = 0 up to h8 = 63, but the tables are
        # written with rank 8 first, so White's square is mirrored to line them up.
        if piece.color == chess.WHITE:
            score += piece_vals[piece.piece_type] + table[chess.square_mirror(square)]
        else:
            score -= piece_vals[piece.piece_type] + table[square]
    return score

def minimax(board):
    """
    Returns the best move for the side to move, using minimax with alpha-beta pruning.
    White is the maximizing player and Black is the minimizing player.

    alpha: the best score White is already guaranteed elsewhere in the tree.
    beta:  the best score Black is already guaranteed elsewhere in the tree.
    Once alpha >= beta, the other side would never allow this position, so the
    remaining moves at this node can be skipped.

    The search plays each move on one board with push() and takes it back with
    pop(), instead of copying the board for every move. That keeps the move
    history, which search_score() needs to detect repetitions, and is faster
    than copying. It works on a copy, so the board passed in isn't changed.
    """

    def max_value(board, alpha, beta, depth):
        """White to move: returns (best score, best move)."""
        # The root (depth 0) was already checked with terminal() below, and
        # shouldn't count as a repetition of itself
        if depth > 0:
            score = search_score(board, depth)
            if score is not None:
                return score, None
        # At the depth limit, keep searching captures so we don't stop mid-exchange
        if depth >= future_turns:
            return quiesce(board, alpha, beta, True, depth), None

        v = float('-inf')
        best = None
        for action in actions(board):
            board.push(action)
            score, _ = min_value(board, alpha, beta, depth + 1)
            board.pop()
            if score > v or best is None:
                v = score
                best = action
            alpha = max(alpha, v)
            if alpha >= beta:
                break  # Black already has a better option elsewhere, so it won't allow this
        return v, best

    def min_value(board, alpha, beta, depth):
        """Black to move: returns (best score, best move)."""
        # See max_value for why the root is skipped
        if depth > 0:
            score = search_score(board, depth)
            if score is not None:
                return score, None
        # At the depth limit, keep searching captures so we don't stop mid-exchange
        if depth >= future_turns:
            return quiesce(board, alpha, beta, False, depth), None

        v = float('inf')
        best = None
        for action in actions(board):
            board.push(action)
            score, _ = max_value(board, alpha, beta, depth + 1)
            board.pop()
            if score < v or best is None:
                v = score
                best = action
            beta = min(beta, v)
            if alpha >= beta:
                break  # White already has a better option elsewhere, so it won't allow this
        return v, best

    if terminal(board):
        return None

    # Search on a copy (with its move history) so the caller's board isn't touched
    board = board.copy()

    if player(board) == chess.WHITE:
        return max_value(board, float('-inf'), float('inf'), 0)[1]
    else:
        return min_value(board, float('-inf'), float('inf'), 0)[1]

def quiesce(board, alpha, beta, maximizing, depth):
    """
    Quiescence search: continues searching only capture moves past the depth limit
    until the position is quiet, then returns its score. This stops the bot from
    scoring a position in the middle of a trade (the horizon effect).
    If the side to move is in check, all legal moves are searched instead, because
    it can't choose to do nothing and might have no captures that escape check.
    maximizing is True when White is to move.
    Like minimax, it plays moves with push() and takes them back with pop().
    """

    # Checkmate, stalemate, or a draw reached during a capture sequence
    score = search_score(board, depth)
    if score is not None:
        return score

    # Stop if the capture/check sequence gets very long
    if depth >= future_turns + max_quiesce_depth:
        return heuristic(board)

    in_check = board.is_check()

    # "Stand pat": when not in check, the side to move can choose not to capture,
    # so the current evaluation is a lower bound for White (or an upper bound for Black).
    if not in_check:
        stand = heuristic(board)
        if maximizing:
            if stand >= beta:
                return stand
            alpha = max(alpha, stand)
        else:
            if stand <= alpha:
                return stand
            beta = min(beta, stand)

    # When in check, every legal move escapes check, so search them all.
    # Otherwise search captures only, best first, so cutoffs happen sooner.
    moves = actions(board) if in_check else capture_moves(board)

    for move in moves:
        board.push(move)
        score = quiesce(board, alpha, beta, not maximizing, depth + 1)
        board.pop()
        # Same alpha-beta cutoffs as in minimax
        if maximizing:
            if score >= beta:
                return score
            alpha = max(alpha, score)
        else:
            if score <= alpha:
                return score
            beta = min(beta, score)
    return alpha if maximizing else beta

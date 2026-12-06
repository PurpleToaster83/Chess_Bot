"""
Tic Tac Toe Player
"""

import copy
import math
import chess

# constants for the heuristic
future_turns = 4
gamma = 0.8

piece_vals = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
}
starting = {
    chess.PAWN: 8,
    chess.KNIGHT: 2,
    chess.BISHOP: 2,
    chess.ROOK: 2,
    chess.QUEEN: 1
}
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

W = chess.WHITE
B = chess.BLACK
EMPTY = None

def initial_state():
    """
    Returns starting state of the board.
    """
    return chess.Board()

def player(board):
    """
    Returns player who has the next turn on a board.
    """
    return board.turn

def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    moves = list(board.legal_moves)
    moves.sort(key=lambda m: board.is_capture(m), reverse=True)
    return moves

def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    b = board.copy(stack=False)
    b.push(action)
    return b

def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    return board.outcome().winner

def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    return board.is_game_over()

def utility(board, depth):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """

    if winner(board) == chess.WHITE:
        return pow(10, 10) * pow(gamma, depth)
    elif winner(board) == chess.BLACK:
        return -1 * pow(10, 10) * pow(gamma, depth)
    else:
        return 0

def heuristic(board):
    current = {
        chess.WHITE: {
            chess.PAWN: 0,
            chess.KNIGHT: 0,
            chess.BISHOP: 0,
            chess.ROOK: 0,
            chess.QUEEN: 0,
        },
        chess.BLACK: {
            chess.PAWN: 0,
            chess.KNIGHT: 0,
            chess.BISHOP: 0,
            chess.ROOK: 0,
            chess.QUEEN: 0,
        }
    }

    position_score = 0
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if not piece:
            continue

        table = TABLES.get(piece.piece_type)
        if table:
            if piece.color == chess.WHITE:
                position_score += table[chess.square_mirror(square)]
            else:
                position_score -= table[square]

        if piece.piece_type != chess.KING:
            current[piece.color][piece.piece_type] += 1

    # calculate based off of pieces remaining
    piece_utility = 0
    for piece_type in piece_vals.keys():
        piece_utility += (-1 * piece_vals[piece_type] * (starting[piece_type] - current[chess.WHITE][piece_type])) + (piece_vals[piece_type] * (starting[piece_type] - current[chess.BLACK][piece_type]))

    return piece_utility + position_score

def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """

    def max_value(board, alpha, beta, depth):
        if terminal(board):
            return utility(board, depth), None
        if depth >= future_turns:
            return quiesce(board, alpha, beta, True), None

        v = float('-inf')
        best = None
        for action in actions(board):
            score, _ = min_value(result(board, action), alpha, beta, depth + 1)
            if score > v or best is None:
                v = score
                best = action
            alpha = max(alpha, v)
            if alpha >= beta:
                break  # min player already has a better option elsewhere
        return v, best

    def min_value(board, alpha, beta, depth):
        if terminal(board):
            return utility(board, depth), None
        if depth >= future_turns:
            return queiesce(board, alpha, beta, False), None

        v = float('inf')
        best = None
        for action in actions(board):
            score, _ = max_value(result(board, action), alpha, beta, depth + 1)
            if score < v or best is None:
                v = score
                best = action
            beta = min(beta, v)
            if alpha >= beta:
                break  # max player already has a better option elsewhere
        return v, best

    if terminal(board):
        return None

    if player(board) == chess.WHITE:
        return max_value(board, float('-inf'), float('inf'), 0)[1]
    else:
        return min_value(board, float('-inf'), float('inf'), 0)[1]

def quiesce(board, alpha, beta, maximizing):
    stand = heuristic(board)
    if maximizing:
        if stand >= beta:
            return stand
        alpha = max(alpha, stand)
    else:
        if stand <= alpha:
            return stand
        beta = min(beta, stand)

    for move in board.legal_moves:
        if not board.is_capture(move):
            continue
        score = quiesce(result(board, move), alpha, beta, not maximizing)
        if maximizing:
            if score >= beta:
                return score
            alpha = max(alpha, score)
        else:
            if score <= alpha:
                return score
            beta = min(beta, score)
    return alpha if maximizing else beta

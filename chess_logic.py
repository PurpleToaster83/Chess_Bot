"""
Tic Tac Toe Player
"""

import copy
import chess

# constants for the heuristic
future_turns = 3
piece_vals = { #TODO: next just rip off chess.coms values and softmax
    chess.PAWN: 1/16,
    chess.KNIGHT: 1/16,
    chess.BISHOP: 1/16,
    chess.ROOK: 1/16,
    chess.QUEEN: 1/16,
}

starting = {
    chess.PAWN: 8,
    chess.KNIGHT: 2,
    chess.BISHOP: 2,
    chess.ROOK: 2,
    chess.QUEEN: 1
}

W = chess.WHITE
B= chess.BLACK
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
    return list(board.legal_moves)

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

def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """

    if winner(board) == chess.WHITE:
        return 1
    elif winner(board) == chess.BLACK:
        return -1
    else:
        return 0

def heuristic(board):
    #TODO: currently just tracks based on all pieces having a 1/16 utility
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

    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece and piece.piece_type != chess.KING:
            current[piece.color][piece.piece_type] += 1

    piece_utility = 0
    for piece_type in piece_vals.keys():
        piece_utility += (-1 * piece_vals[piece_type] * (starting[piece_type] - current[chess.WHITE][piece_type])) + (piece_vals[piece_type] * (starting[piece_type] - current[chess.BLACK][piece_type]))

    return piece_utility

def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """

#adapted from lecture 0's slideshow (slides #285, #286)

    #function to maximize score
    # def max_value(board, alpha, beta):

    #     #check if the board is already a terminal case
    #     if terminal(board):
    #         return (utility(board), None, float('inf'), utility(board))

    #     v = float('-inf')

    #     for action in actions(board):
    #         minimum = min_value(result(board, action), alpha, beta) #call min_value to search deeper
    #         if minimum[0] > v:
    #             v = minimum[0]

    #             #perform alpha-beta pruning
    #             alpha = max(minimum[2], minimum[3], alpha)
    #             best = action

    #             #check for prune case
    #             if alpha >= beta:
    #                 break

    #     return (v, best, alpha, beta)

    #function to minimize score
    # def min_value(board, alpha, beta):

    #     #check if the board is already a terminal case
    #     if terminal(board):
    #         return (utility(board), None, utility(board), float('-inf'))

    #     v = float('inf')

    #     for action in actions(board):
    #         maximum = max_value(result(board, action), alpha, beta) #call max_value to search deeper
    #         if maximum[0] < v:
    #             v = maximum[0]

    #             #perform alpha-beta pruning
    #             beta = min(maximum[2], maximum[3], beta)
    #             best = action

    #             #check for prune case
    #             if alpha >= beta:
    #                 break

    #     return (v, best, alpha, beta)

    def max_value(board, steps_down):
        if terminal(board):
            return(utility(board), None)

        if steps_down >= future_turns:
            return (heuristic(board), None)

        v = float('-inf')
        for action in actions(board):
            minimum = min_value(result(board, action), steps_down + 1)
            if minimum[0] > v:
                v = minimum[0]
                best = action
        return (v, best)

    def min_value(board, steps_down):
        if terminal(board):
            return(utility(board), None)

        if steps_down >= future_turns:
            return (heuristic(board), None)

        v = float('inf')
        for action in actions(board):
            minimum = max_value(result(board, action), steps_down + 1)
            if minimum[0] < v:
                v = minimum[0]
                best = action
        return (v, best)

    if terminal(board):
        return None

    #call max_val or min_val first if X or O
    if player(board) == chess.WHITE:
        # moves = max_value(board, float('-inf'), float('inf'))
        moves = max_value(board, 0)
        return moves[1]

    if player(board) == chess.BLACK:
        # moves = min_value(board, float('-inf'), float('inf'))
        moves = min_value(board, 0)
        return moves[1]

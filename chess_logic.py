"""
Tic Tac Toe Player
"""

import copy
import math
import chess

# constants for the heuristic
future_turns = 5
gamma = 0.2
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
        return pow(10, 10) * pow(gamma, steps_down)
    elif winner(board) == chess.BLACK:
        return -1 * pow(10, 10) * pow(gamma, steps_down)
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

    def max_value(board, alpha, beta, depth):
        if terminal(board):
            return utility(board), None
        if depth >= future_turns:
            return heuristic(board), None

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
            return utility(board), None
        if depth >= future_turns:
            return heuristic(board), None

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

import random
from src.config import (
    SHAPES, PIECE_COLORS,
    PIECE_WEIGHTS_CALM, PIECE_WEIGHTS_CHALLENGE, PIECE_WEIGHTS_EMERGENCY,
    BOARD_ROWS, BOARD_COLS
)


class Piece:
    def __init__(self, piece_type, color=None):
        self.piece_type = piece_type
        self.rotations = SHAPES[piece_type]
        self.rotation_index = 0
        self.color = color if color is not None else PIECE_COLORS.get(piece_type, (200, 200, 200))

    @property
    def cells(self):
        return self.rotations[self.rotation_index]

    def bounding_box(self):
        cells = self.cells
        min_x = min(c[0] for c in cells)
        max_x = max(c[0] for c in cells)
        min_y = min(c[1] for c in cells)
        max_y = max(c[1] for c in cells)
        return max_x - min_x + 1, max_y - min_y + 1

    def rotate(self):
        self.rotation_index = (self.rotation_index + 1) % len(self.rotations)


def get_difficulty_weights(board=None, score=0, combo=0):
    if board is not None:
        occupied = sum(1 for r in range(BOARD_ROWS) for c in range(BOARD_COLS) if board.grid[r][c] is not None)
        if occupied >= 38:  # >= 60% of 64 cells
            return PIECE_WEIGHTS_EMERGENCY
    if score >= 500 or combo >= 3:
        return PIECE_WEIGHTS_CHALLENGE
    return PIECE_WEIGHTS_CALM


def generate_piece(piece_colors=None, weights=None, rng=random):
    types = list(SHAPES.keys())
    w_dict = weights or PIECE_WEIGHTS_CALM
    w_list = [w_dict.get(t, 1) for t in types]
    piece_type = rng.choices(types, weights=w_list, k=1)[0]
    color = (piece_colors.get(piece_type) if piece_colors else None) or PIECE_COLORS.get(piece_type, (200, 200, 200))
    piece = Piece(piece_type, color)
    piece.rotation_index = rng.randrange(len(piece.rotations))
    return piece


def generate_round(piece_colors=None, board=None, score=0, combo=0, rng=random):
    weights = get_difficulty_weights(board, score, combo)
    for _ in range(8):
        round_pieces = [generate_piece(piece_colors, weights, rng=rng) for _ in range(3)]
        if board is None or _round_can_fit(round_pieces, board):
            return round_pieces
    # ponytail: fallback if board is full or heavily constrained
    return round_pieces


def _round_can_fit(pieces, board):
    for piece in pieces:
        for gy in range(BOARD_ROWS):
            for gx in range(BOARD_COLS):
                cells = [(gx + cx, gy + cy) for cx, cy in piece.cells]
                if board.is_valid_position(cells):
                    return True
    return False

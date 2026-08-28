GAME_VERSION = "1.0.0"
GITHUB_REPO = "https://github.com/Oskili/BlockBast.git"

FPS = 60

BOARD_ROWS = 8
BOARD_COLS = 8
CELL_SIZE = 60
BOARD_OFFSET_X = 40
BOARD_OFFSET_Y = 80
BOARD_WIDTH = BOARD_COLS * CELL_SIZE
BOARD_HEIGHT = BOARD_ROWS * CELL_SIZE

SIDEBAR_X = BOARD_OFFSET_X + BOARD_WIDTH + 40
SIDEBAR_WIDTH = 200

WINDOW_WIDTH = SIDEBAR_X + SIDEBAR_WIDTH + 40
WINDOW_HEIGHT = BOARD_OFFSET_Y + BOARD_HEIGHT + 85

PIECE_PREVIEW_SIZE = 26
NEXT_PIECES_Y = 130
NEXT_PIECE_SPACING = 135

BG_COLOR = (30, 30, 40)
BOARD_BG_COLOR = (50, 50, 60)
BOARD_BORDER_COLOR = (100, 100, 120)
CELL_BORDER_COLOR = (65, 65, 78)
EMPTY_CELL_COLOR = (40, 40, 52)
VALID_PLACE_COLOR = (0, 200, 100, 80)
INVALID_PLACE_COLOR = (200, 50, 50, 80)
TEXT_COLOR = (240, 240, 240)
HIGHLIGHT_COLOR = (255, 215, 0)

PIECE_COLORS = {
    "dot": (255, 215, 0),
    "line2": (0, 220, 220),
    "line3": (0, 180, 255),
    "I": (0, 120, 255),
    "line5": (30, 80, 255),
    "O": (255, 230, 50),
    "sq3": (255, 120, 0),
    "L": (255, 165, 0),
    "J": (100, 100, 255),
    "T": (160, 80, 255),
    "S": (0, 220, 100),
    "Z": (255, 80, 80),
    "corner2": (255, 130, 180),
    "corner3": (200, 50, 120),
}

PIECE_WEIGHTS_CALM = {
    "dot": 5,
    "line2": 5,
    "line3": 4,
    "corner2": 4,
    "O": 3,
    "I": 3,
    "L": 3,
    "J": 3,
    "T": 3,
    "S": 3,
    "Z": 3,
    "corner3": 1,
    "line5": 1,
    "sq3": 1,
}

PIECE_WEIGHTS_CHALLENGE = {
    "dot": 2,
    "line2": 2,
    "line3": 3,
    "corner2": 3,
    "O": 4,
    "I": 4,
    "L": 4,
    "J": 4,
    "T": 4,
    "S": 4,
    "Z": 4,
    "corner3": 3,
    "line5": 3,
    "sq3": 3,
}

PIECE_WEIGHTS_EMERGENCY = {
    "dot": 8,
    "line2": 8,
    "line3": 6,
    "corner2": 6,
    "O": 3,
    "I": 3,
    "L": 2,
    "J": 2,
    "T": 2,
    "S": 2,
    "Z": 2,
    "corner3": 0,
    "line5": 0,
    "sq3": 0,
}

PIECE_WEIGHTS = PIECE_WEIGHTS_CALM

SHAPES = {
    "dot": [
        [(0, 0)]
    ],
    "line2": [
        [(0, 0), (1, 0)],
        [(0, 0), (0, 1)]
    ],
    "line3": [
        [(0, 0), (1, 0), (2, 0)],
        [(0, 0), (0, 1), (0, 2)]
    ],
    "I": [
        [(0, 0), (1, 0), (2, 0), (3, 0)],
        [(0, 0), (0, 1), (0, 2), (0, 3)]
    ],
    "line5": [
        [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
        [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)]
    ],
    "O": [
        [(0, 0), (1, 0), (0, 1), (1, 1)]
    ],
    "sq3": [
        [(x, y) for x in range(3) for y in range(3)]
    ],
    "corner2": [
        [(0, 0), (1, 0), (0, 1)],
        [(0, 0), (1, 0), (1, 1)],
        [(1, 0), (0, 1), (1, 1)],
        [(0, 0), (0, 1), (1, 1)]
    ],
    "corner3": [
        [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
        [(2, 0), (2, 1), (2, 2), (0, 2), (1, 2)],
        [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]
    ],
    "L": [
        [(0, 0), (0, 1), (0, 2), (1, 2)],
        [(0, 0), (1, 0), (2, 0), (0, 1)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
        [(2, 0), (0, 1), (1, 1), (2, 1)]
    ],
    "J": [
        [(1, 0), (1, 1), (1, 2), (0, 2)],
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(0, 0), (1, 0), (0, 1), (0, 2)],
        [(0, 0), (1, 0), (2, 0), (2, 1)]
    ],
    "T": [
        [(0, 0), (1, 0), (2, 0), (1, 1)],
        [(0, 0), (0, 1), (0, 2), (1, 1)],
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (0, 1)]
    ],
    "S": [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(0, 0), (0, 1), (1, 1), (1, 2)]
    ],
    "Z": [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(1, 0), (0, 1), (1, 1), (0, 2)]
    ],
}

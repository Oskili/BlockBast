from src.config import BOARD_ROWS, BOARD_COLS


class Board:
    def __init__(self):
        self.grid = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]

    def is_valid_position(self, world_cells):
        for x, y in world_cells:
            if x < 0 or x >= BOARD_COLS or y < 0 or y >= BOARD_ROWS:
                return False
            if self.grid[y][x] is not None:
                return False
        return True

    def place_piece(self, world_cells, color):
        if not self.is_valid_position(world_cells):
            return False
        for x, y in world_cells:
            self.grid[y][x] = color
        return True

    def clear_lines(self):
        rows_to_clear = [r for r in range(BOARD_ROWS) if all(self.grid[r])]
        cols_to_clear = [c for c in range(BOARD_COLS) if all(self.grid[r][c] for r in range(BOARD_ROWS))]

        cells_cleared = set()
        for r in rows_to_clear:
            for c in range(BOARD_COLS):
                if self.grid[r][c] is not None:
                    cells_cleared.add((c, r))
        for c in cols_to_clear:
            for r in range(BOARD_ROWS):
                if self.grid[r][c] is not None:
                    cells_cleared.add((c, r))

        count = len(cells_cleared)
        for c, r in cells_cleared:
            self.grid[r][c] = None

        return count, len(rows_to_clear) + len(cols_to_clear), cells_cleared

    def preview_cleared_lines(self, world_cells):
        if not self.is_valid_position(world_cells):
            return []
        placed = set(world_cells)
        rows_to_clear = [r for r in range(BOARD_ROWS) if all((c, r) in placed or self.grid[r][c] is not None for c in range(BOARD_COLS))]
        cols_to_clear = [c for c in range(BOARD_COLS) if all((c, r) in placed or self.grid[r][c] is not None for r in range(BOARD_ROWS))]
        cells = set()
        for r in rows_to_clear:
            for c in range(BOARD_COLS):
                cells.add((c, r))
        for c in cols_to_clear:
            for r in range(BOARD_ROWS):
                cells.add((c, r))
        return list(cells)

    def is_empty(self):
        return all(self.grid[r][c] is None for r in range(BOARD_ROWS) for c in range(BOARD_COLS))

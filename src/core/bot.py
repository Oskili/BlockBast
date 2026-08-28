import random
import math
import pygame
from src.config import BOARD_ROWS, BOARD_COLS, PIECE_PREVIEW_SIZE
from src.core.board import Board
from src.core.pieces import generate_round
from src.core.scoring import Scoring
from src.systems.themes import get_theme
from src.systems.particles import ParticleSystem


def evaluate_board_move(board, cells):
    temp_grid = [row[:] for row in board.grid]
    for x, y in cells:
        temp_grid[y][x] = (255, 255, 255)

    # 1. Check completed lines
    rows_cleared = sum(1 for r in range(BOARD_ROWS) if all(temp_grid[r]))
    cols_cleared = sum(1 for c in range(BOARD_COLS) if all(temp_grid[r][c] for r in range(BOARD_ROWS)))
    lines = rows_cleared + cols_cleared
    score = lines * 160

    # 2. Adjacency / compactness bonus
    adjacency = 0
    for x, y in cells:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < BOARD_COLS and 0 <= ny < BOARD_ROWS:
                if board.grid[ny][nx] is not None:
                    adjacency += 3
            else:
                adjacency += 1

    score += adjacency

    # 3. Penalty for isolated holes created
    holes = 0
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            if temp_grid[r][c] is None:
                blocked_neighbors = 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = c + dx, r + dy
                    if nx < 0 or nx >= BOARD_COLS or ny < 0 or ny >= BOARD_ROWS or temp_grid[ny][nx] is not None:
                        blocked_neighbors += 1
                if blocked_neighbors >= 3:
                    holes += 1
    score -= holes * 12

    # 4. Bottom preference
    avg_y = sum(y for _, y in cells) / len(cells)
    score += avg_y * 1.5

    return score


def find_best_move(board, piece):
    best_score = -float('inf')
    best_move = None

    for rot_idx, shape in enumerate(piece.rotations):
        for gy in range(BOARD_ROWS):
            for gx in range(BOARD_COLS):
                cells = [(gx + cx, gy + cy) for cx, cy in shape]
                if board.is_valid_position(cells):
                    score = evaluate_board_move(board, cells)
                    if score > best_score:
                        best_score = score
                        best_move = (rot_idx, gx, gy, cells)

    return best_move


class BackgroundAutoGame:
    """
    Self-playing Block Blast demo running smoothly in the background,
    rendering the COMPLETE game interface (board, sidebar, pieces, score, particles).
    """
    def __init__(self):
        self.board = Board()
        self.scoring = Scoring()
        self.particles = ParticleSystem()
        self.round_pieces = []
        self.action_timer = 0.0
        self.step_delay = 0.95
        self.reset_delay = 0.0
        self.pulse_timer = 0.0
        self.theme_key = "dark"
        
        self.font_large = pygame.font.SysFont("Segoe UI", 36, bold=True)
        self.font_medium = pygame.font.SysFont("Segoe UI", 22)
        self.font_small = pygame.font.SysFont("Segoe UI", 16)
        
        self._new_round()

    def _new_round(self):
        t = get_theme(self.theme_key)
        self.round_pieces = generate_round(t["pieces"], self.board, self.scoring.score, self.scoring.combo)

    def reset(self):
        self.board = Board()
        self.scoring.reset()
        self._new_round()
        self.reset_delay = 0.0

    def update(self, dt, current_theme="dark"):
        self.theme_key = current_theme
        self.pulse_timer += dt
        self.particles.update(dt)

        if self.reset_delay > 0:
            self.reset_delay -= dt
            if self.reset_delay <= 0:
                self.reset()
            return

        self.action_timer += dt
        if self.action_timer < self.step_delay:
            return

        self.action_timer = 0.0

        if not self.round_pieces:
            self._new_round()

        best_piece_idx = None
        best_move_info = None
        best_move_score = -float('inf')

        for idx, piece in enumerate(self.round_pieces):
            move = find_best_move(self.board, piece)
            if move is not None:
                rot_idx, gx, gy, cells = move
                score = evaluate_board_move(self.board, cells)
                if score > best_move_score:
                    best_move_score = score
                    best_piece_idx = idx
                    best_move_info = move

        if best_piece_idx is not None and best_move_info is not None:
            rot_idx, gx, gy, cells = best_move_info
            piece = self.round_pieces.pop(best_piece_idx)
            piece.rotation_index = rot_idx

            if self.board.place_piece(cells, piece.color):
                self.scoring.on_piece_placed()
                count, lines, cleared_coords = self.board.clear_lines()
                if lines > 0:
                    points = self.scoring.on_lines_cleared(count, lines)
                    t = get_theme(self.theme_key)
                    for cx, cy in cleared_coords:
                        self.particles.emit_line(0, 0, 1, [(cx, cy)], t["highlight"])
                else:
                    self.scoring.on_no_lines()
        else:
            self.reset_delay = 1.4

    def _draw_bevel_block(self, surface, x, y, size, color, radius=4):
        if not color:
            return
        rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(surface, color, rect, border_radius=radius)
        hi = tuple(min(255, c + 45) for c in color[:3])
        pygame.draw.line(surface, hi, (x + 2, y + 2), (x + size - 3, y + 2), 2)
        pygame.draw.line(surface, hi, (x + 2, y + 2), (x + 2, y + size - 3), 2)
        sh = tuple(max(0, c - 45) for c in color[:3])
        pygame.draw.line(surface, sh, (x + 2, y + size - 2), (x + size - 2, y + size - 2), 2)
        pygame.draw.line(surface, sh, (x + size - 2, y + 2), (x + size - 2, y + size - 2), 2)

    def draw(self, surface, screen_w, screen_h):
        t = get_theme(self.theme_key)
        surface.fill(t["bg"])

        # Compute full game responsive layout
        sidebar_w = 200
        margin_top = 80
        margin_bottom = 80
        
        avail_w = max(280, screen_w - sidebar_w - 90)
        avail_h = max(280, screen_h - margin_top - margin_bottom)
        
        cell_size = max(34, min(avail_w // BOARD_COLS, avail_h // BOARD_ROWS, 75))
        board_w = BOARD_COLS * cell_size
        board_h = BOARD_ROWS * cell_size
        
        total_content_w = board_w + 40 + sidebar_w
        board_x = max(20, (screen_w - total_content_w) // 2)
        board_y = max(60, (screen_h - board_h - 20) // 2)
        sidebar_x = board_x + board_w + 40

        # Draw Board
        board_rect = pygame.Rect(board_x, board_y, board_w, board_h)
        pygame.draw.rect(surface, t["board_bg"], board_rect)
        pygame.draw.rect(surface, t["board_border"], board_rect, 3)

        # Fever Mode glowing border if combo >= 4
        if self.scoring.combo >= 4:
            fever_pulse = abs(math.sin(self.pulse_timer * 8))
            glow_col = (255, int(130 + 100 * fever_pulse), 20)
            pygame.draw.rect(surface, glow_col, board_rect.inflate(8, 8), 4, border_radius=6)
            fever_txt = self.font_medium.render("🔥 FIEBRE x2 🔥", True, (255, 190, 40))
            surface.blit(fever_txt, (board_x + 180, 50))

        # Cells
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                x = board_x + c * cell_size
                y = board_y + r * cell_size
                cell_val = self.board.grid[r][c]
                if cell_val:
                    self._draw_bevel_block(surface, x, y, cell_size - 1, cell_val, radius=4)
                else:
                    pygame.draw.rect(surface, t["empty_cell"], (x, y, cell_size - 1, cell_size - 1), border_radius=3)

        # Particles on board
        self.particles.draw(surface)

        # Score HUD at top
        score_label = self.font_medium.render("Puntaje", True, t["text"])
        surface.blit(score_label, (board_x, 15))
        score_val = self.font_large.render(str(self.scoring.score), True, t["highlight"])
        surface.blit(score_val, (board_x, 42))

        if self.scoring.combo > 1:
            combo_text = self.font_medium.render(f"Combo x{self.scoring.combo}", True, (255, 150, 50))
            surface.blit(combo_text, (board_x + 180, 25))

        # Sidebar Header
        sidebar_label = self.font_medium.render("Piezas", True, t["text"])
        surface.blit(sidebar_label, (sidebar_x + sidebar_w // 2 - sidebar_label.get_width() // 2, max(60, board_y - 20)))

        # 3 Sidebar Piece Slots
        center_x = sidebar_x + sidebar_w // 2
        slot_spacing = int(cell_size * 2.2)
        slot_start_y = max(120, board_y + 45)
        slot_w, slot_h = (130, int(cell_size * 1.8))

        for i in range(3):
            cy = slot_start_y + i * slot_spacing
            slot_rect = pygame.Rect(center_x - slot_w // 2, cy - slot_h // 2, slot_w, slot_h)
            pygame.draw.rect(surface, t["empty_cell"], slot_rect, border_radius=8)
            pygame.draw.rect(surface, t["board_border"], slot_rect, 1, border_radius=8)

        # Render pieces in slots
        for i, piece in enumerate(self.round_pieces):
            cy = slot_start_y + i * slot_spacing
            min_x = min(c[0] for c in piece.cells)
            max_x = max(c[0] for c in piece.cells)
            min_y = min(c[1] for c in piece.cells)
            max_y = max(c[1] for c in piece.cells)
            w_cells = max(1, max_x - min_x + 1)
            h_cells = max(1, max_y - min_y + 1)
            psize = min(min(26, cell_size // 2), 100 // w_cells, 85 // h_cells)
            pw = w_cells * psize
            ph = h_cells * psize
            ox = center_x - pw // 2 - min_x * psize
            oy = cy - ph // 2 - min_y * psize

            for cx, cy_p in piece.cells:
                rx = ox + cx * psize
                ry = oy + cy_p * psize
                self._draw_bevel_block(surface, rx, ry, psize - 2, piece.color, radius=3)

        # Balanced translucent overlay so menus remain perfectly legible over the full game
        scrim = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        scrim.fill((10, 12, 18, 120))
        surface.blit(scrim, (0, 0))

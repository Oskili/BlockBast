import pygame
import sys
import random
import math
from src.config import (
    FPS, WINDOW_WIDTH, WINDOW_HEIGHT, BOARD_ROWS, BOARD_COLS,
    PIECE_PREVIEW_SIZE, NEXT_PIECES_Y, NEXT_PIECE_SPACING,
)
from src.core.board import Board
from src.core.pieces import generate_round
from src.core.scoring import Scoring
from src.systems.storage import Storage
from src.systems.themes import get_theme
from src.systems.particles import ParticleSystem
from src.systems.sound import SoundManager
from src.systems.network import NetworkManager
from src.ui.screens import ScreenManager
from src.ui.widgets import Button


class ReturningPiece:
    def __init__(self, piece, start_pos, target_pos, start_size, target_size, duration=0.15):
        self.piece = piece
        self.start_pos = start_pos
        self.target_pos = target_pos
        self.start_size = start_size
        self.target_size = target_size
        self.duration = duration
        self.time = 0.0

    def update(self, dt):
        self.time += dt
        return self.time < self.duration

    def get_render_state(self):
        t = min(1.0, self.time / self.duration) if self.duration > 0 else 1.0
        ease = 1.0 - (1.0 - t) ** 3
        curr_x = self.start_pos[0] + (self.target_pos[0] - self.start_pos[0]) * ease
        curr_y = self.start_pos[1] + (self.target_pos[1] - self.start_pos[1]) * ease
        curr_size = self.start_size + (self.target_size - self.start_size) * ease
        return curr_x, curr_y, max(4, int(curr_size))


class Game:
    def __init__(self):
        pygame.init()
        self.width = WINDOW_WIDTH
        self.height = WINDOW_HEIGHT
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption("Block Blast")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("Segoe UI", 36, bold=True)
        self.font_medium = pygame.font.SysFont("Segoe UI", 22)
        self.font_small = pygame.font.SysFont("Segoe UI", 16)

        self.storage = Storage()
        self.screens = ScreenManager(self.storage, self.width, self.height)
        self.particles = ParticleSystem()
        self.sound = SoundManager()
        self.network = NetworkManager()
        self.board = Board()
        self.scoring = Scoring()
        self.round_pieces = []
        self.returning_pieces = []
        self.dragging = None
        self.preview_cells = []
        self.preview_valid = False
        self.preview_cleared = []
        self.pulse_timer = 0.0
        self.game_mode = "classic"
        self.timer = 0
        self.games_played = 0
        self.current_theme = self.storage.get_theme()
        self.playtime_accumulator = 0.0

        self.multiplayer = False
        self.current_player = 1
        self.player1_alive = True
        self.player2_alive = True
        self.player1_board = None
        self.player2_board = None
        self.player1_scoring = None
        self.player2_scoring = None
        self.multi_timer = 120.0
        self.rival_board_grid = None
        self.rival_score = 0
        self.rival_combo = 0
        self.rival_alive = True
        self.shake_time = 0.0
        self.shake_intensity = 0

        self._recalculate_layout()

    def _recalculate_layout(self):
        # Calculate dynamic cell size & board offsets
        sidebar_w = 200
        margin_top = 80
        margin_bottom = 80
        
        avail_w = max(280, self.width - sidebar_w - 90)
        avail_h = max(280, self.height - margin_top - margin_bottom)
        
        self.cell_size = max(34, min(avail_w // BOARD_COLS, avail_h // BOARD_ROWS, 75))
        self.board_w = BOARD_COLS * self.cell_size
        self.board_h = BOARD_ROWS * self.cell_size
        
        total_content_w = self.board_w + 40 + sidebar_w
        self.board_x = max(20, (self.width - total_content_w) // 2)
        self.board_y = max(60, (self.height - self.board_h - 20) // 2)
        self.sidebar_x = self.board_x + self.board_w + 40
        self.sidebar_w = sidebar_w
        
        # Bottom HUD buttons
        btn_w = 160
        btn_h = 42
        btn_y = self.board_y + self.board_h + 16
        sound_status = "🔊 Sonido: ON [M]" if self.sound.enabled else "🔇 Sonido: OFF [M]"
        self.hud_pause_btn = Button(self.board_x, btn_y, btn_w, btn_h, "⏸ Pausa [ESC]", self.font_small, (45, 50, 65))
        self.hud_sound_btn = Button(self.board_x + btn_w + 15, btn_y, btn_w + 15, btn_h, sound_status, self.font_small, (45, 50, 65))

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

    def _new_round(self):
        t = get_theme(self.current_theme)
        self.round_pieces = generate_round(t["pieces"], self.board, self.scoring.score, self.scoring.combo)

    def _start_game(self):
        self.board = Board()
        self.scoring.reset()
        self.round_pieces = []
        self.dragging = None
        self.preview_cells = []
        self.preview_valid = False
        self.preview_cleared = []
        self.game_mode = self.screens.selected_mode

        if self.game_mode == "multiplayer":
            self.multiplayer = True
            self.current_player = 1
            self.player1_alive = True
            self.player2_alive = True
            self.player1_board = Board()
            self.player2_board = Board()
            self.player1_scoring = Scoring()
            self.player2_scoring = Scoring()
            t = get_theme(self.current_theme)
            self.player1_pieces = generate_round(t["pieces"], self.player1_board, self.player1_scoring.score, self.player1_scoring.combo)
            self.player2_pieces = generate_round(t["pieces"], self.player2_board, self.player2_scoring.score, self.player2_scoring.combo)
            self.multi_timer = 120.0
            self.board = self.player1_board
            self.scoring = self.player1_scoring
            self.round_pieces = self.player1_pieces
        elif self.game_mode == "online_versus":
            self.multiplayer = False
            self.timer = 120.0
            self.rival_board_grid = [[None for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
            self.rival_score = 0
            self.rival_combo = 0
            self.rival_alive = True
            self._new_round()
            self.network.send_state(self.board.grid, self.scoring.score, self.scoring.combo, self.timer, is_alive=True)
        else:
            self.multiplayer = False
            self._new_round()
            if self.game_mode == "timed":
                self.timer = 120.0

        self.screens.state = "playing"

    def _switch_player(self):
        if self.current_player == 1:
            self.player1_board = self.board
            self.player1_scoring = self.scoring
            self.player1_pieces = self.round_pieces
            if self.player2_alive:
                self.current_player = 2
                self.board = self.player2_board
                self.scoring = self.player2_scoring
                self.round_pieces = self.player2_pieces
        else:
            self.player2_board = self.board
            self.player2_scoring = self.scoring
            self.player2_pieces = self.round_pieces
            if self.player1_alive:
                self.current_player = 1
                self.board = self.player1_board
                self.scoring = self.player1_scoring
                self.round_pieces = self.player1_pieces

    def _get_drag_offsets(self, piece):
        min_x = min(c[0] for c in piece.cells)
        max_x = max(c[0] for c in piece.cells)
        min_y = min(c[1] for c in piece.cells)
        max_y = max(c[1] for c in piece.cells)
        return int(((min_x + max_x + 1) / 2.0) * self.cell_size), int(((min_y + max_y + 1) / 2.0) * self.cell_size)

    def _get_sidebar_piece_positions(self):
        positions = []
        center_x = self.sidebar_x + self.sidebar_w // 2
        is_versus = (self.game_mode == "online_versus")
        spacing = 75 if is_versus else int(self.cell_size * 2.2)
        start_y = max(100, self.board_y + 30) if is_versus else max(120, self.board_y + 45)
        max_box_w = 70 if is_versus else 100
        max_box_h = 60 if is_versus else 85
        max_psize = 18 if is_versus else min(26, self.cell_size // 2)

        for i, piece in enumerate(self.round_pieces):
            cy = start_y + i * spacing
            min_x = min(c[0] for c in piece.cells)
            max_x = max(c[0] for c in piece.cells)
            min_y = min(c[1] for c in piece.cells)
            max_y = max(c[1] for c in piece.cells)
            w_cells = max(1, max_x - min_x + 1)
            h_cells = max(1, max_y - min_y + 1)
            psize = min(max_psize, max_box_w // w_cells, max_box_h // h_cells)
            pw = w_cells * psize
            ph = h_cells * psize
            ox = center_x - pw // 2 - min_x * psize
            oy = cy - ph // 2 - min_y * psize
            positions.append((ox, oy, psize))
        return positions

    def _find_nearest_piece(self, mx, my):
        if not self.round_pieces:
            return None
        cx = self.sidebar_x + self.sidebar_w // 2
        is_versus = (self.game_mode == "online_versus")
        spacing = 75 if is_versus else int(self.cell_size * 2.2)
        start_y = max(100, self.board_y + 30) if is_versus else max(120, self.board_y + 45)
        return min(range(len(self.round_pieces)), key=lambda i: (mx - cx) ** 2 + (my - (start_y + i * spacing)) ** 2)

    def _update_preview(self, mx, my):
        self.preview_cells = []
        self.preview_valid = False
        self.preview_cleared = []
        if not self.dragging:
            return
        ox, oy = self._get_drag_offsets(self.dragging)
        gx = round((mx - self.board_x - ox) / self.cell_size)
        gy = round((my - self.board_y - oy) / self.cell_size)
        cells = [(gx + cx, gy + cy) for cx, cy in self.dragging.cells]
        self.preview_cells = cells
        self.preview_valid = self.board.is_valid_position(cells)
        if self.preview_valid:
            self.preview_cleared = self.board.preview_cleared_lines(cells)

    def _place(self):
        if self.dragging is None:
            return
        mx, my = pygame.mouse.get_pos()
        ox, oy = self._get_drag_offsets(self.dragging)
        if not self.preview_valid or not self.board.place_piece(self.preview_cells, self.dragging.color):
            slot_idx = len(self.round_pieces)
            self.round_pieces.append(self.dragging)
            positions = self._get_sidebar_piece_positions()
            if slot_idx < len(positions):
                target_ox, target_oy, target_psize = positions[slot_idx]
                self.returning_pieces.append(ReturningPiece(
                    self.dragging,
                    (mx - ox, my - oy),
                    (target_ox, target_oy),
                    self.cell_size - 2,
                    target_psize - 2,
                    duration=0.15
                ))
            self.dragging = None
            self.preview_cells = []
            self.preview_cleared = []
            return
        placed_cells = self.preview_cells[:]
        placed_color = self.dragging.color
        self.scoring.on_piece_placed()
        self.sound.play("place")
        self.storage.increment_stat("total_pieces_placed", 1)

        # Micro-thump screen shake and multi-color placement shockwaves
        self.shake_time = 0.04
        self.shake_intensity = 1
        self.particles.emit_placement(self.board_x, self.board_y, self.cell_size, placed_cells, placed_color)

        cx_avg = sum(x for x, y in placed_cells) / len(placed_cells)
        cy_avg = sum(y for x, y in placed_cells) / len(placed_cells)
        impact_x = self.board_x + int(cx_avg * self.cell_size) + self.cell_size // 2
        impact_y = self.board_y + int(cy_avg * self.cell_size) + self.cell_size // 2

        self.preview_cells = []
        self.preview_valid = False
        self.preview_cleared = []
        self.dragging = None

        cleared_count, lines, cleared_coords = self.board.clear_lines()
        if lines > 0:
            was_fever = self.scoring.combo >= 4
            points = self.scoring.on_lines_cleared(cleared_count, lines)
            is_fever = self.scoring.combo >= 4
            if is_fever:
                points *= 2
                if not was_fever:
                    self.sound.play("fever")
                    self.particles.emit_text(impact_x, impact_y - 100, "🔥 ¡MODO FIEBRE x2! 🔥", (255, 190, 30), self.font_large, duration=1.4, rainbow=True)

            self.storage.increment_stat("total_lines_cleared", lines)
            self.storage.increment_stat("total_score", points)
            self.storage.update_max_stat("max_combo", self.scoring.combo)
            
            # Multi-color beam flashes, confetti, and expanding shockwaves
            self.particles.emit_line_clear(
                self.board_x, self.board_y, self.cell_size,
                cleared_coords, lines_count=lines, combo=self.scoring.combo
            )

            # High combo celebratory bursts
            if self.scoring.combo >= 2 or lines >= 2:
                self.particles.emit_combo_burst(impact_x, impact_y, self.scoring.combo)
            
            # Floating text popups with pop-in scale and rainbow effects
            self.particles.emit_text(impact_x, impact_y, f"+{points}", (255, 235, 40), self.font_large, rainbow=(is_fever or lines >= 3))
            if self.scoring.combo > 1:
                self.particles.emit_text(impact_x, impact_y - 32, f"COMBO x{self.scoring.combo}!", (255, 140, 20), self.font_medium, rainbow=True)
            if lines >= 2:
                labels = {2: "¡DOBLE!", 3: "¡TRIPLE!", 4: "¡CUÁDRUPLE!"}
                label_txt = labels.get(lines, f"¡{lines} LÍNEAS!")
                self.particles.emit_text(impact_x, impact_y - 58, label_txt, (0, 255, 230), self.font_large if lines >= 3 else self.font_medium, rainbow=(lines >= 3))

            # Timed mode time bonus
            if self.game_mode == "timed":
                bonus_table = {1: 3, 2: 6, 3: 10, 4: 15}
                combo_bonus = max(0, (self.scoring.combo - 1) * 2)
                extra_time = bonus_table.get(lines, lines * 4) + combo_bonus
                self.timer += extra_time
                self.particles.emit_text(impact_x, impact_y - 85, f"+{extra_time}s!", (80, 255, 120), self.font_large)

            # Punchy dynamic screen shake on multi-line or combos
            self.shake_time = min(0.35, 0.14 + lines * 0.05 + self.scoring.combo * 0.02)
            self.shake_intensity = min(9, 2 + lines * 2 + self.scoring.combo)

            if self.storage.unlock_achievement("first_line"):
                self.screens.show_achievement("Primera Linea")
            self._check_achievements()
            self.sound.play_combo(self.scoring.combo)
        else:
            self.scoring.on_no_lines()
            self.storage.increment_stat("total_score", 10)
            self.particles.emit_text(impact_x, impact_y, "+10", (220, 220, 160), self.font_small)

        if self.game_mode == "online_versus":
            self.network.send_state(self.board.grid, self.scoring.score, self.scoring.combo, self.timer, is_alive=True)

        if self.multiplayer:
            self._switch_player()
            if not self.round_pieces:
                t = get_theme(self.current_theme)
                self.round_pieces = generate_round(t["pieces"], self.board, self.scoring.score, self.scoring.combo)
                if self.current_player == 1:
                    self.player1_pieces = self.round_pieces
                else:
                    self.player2_pieces = self.round_pieces

            if not self._can_any_piece_fit():
                if self.current_player == 1:
                    self.player1_alive = False
                    self.particles.emit_text(self.board_x + self.board_w // 2, self.board_y + self.board_h // 2, "¡Jugador 1 Bloqueado!", (255, 100, 100), self.font_medium)
                else:
                    self.player2_alive = False
                    self.particles.emit_text(self.board_x + self.board_w // 2, self.board_y + self.board_h // 2, "¡Jugador 2 Bloqueado!", (255, 100, 100), self.font_medium)

                if self.player1_alive or self.player2_alive:
                    self._switch_player()
                else:
                    self._end_game()
        else:
            if not self.round_pieces:
                self._new_round()
                if self.game_mode == "online_versus":
                    self.network.send_state(self.board.grid, self.scoring.score, self.scoring.combo, self.timer, is_alive=True)
            if not self._can_any_piece_fit():
                if self.game_mode == "zen":
                    self._zen_auto_rescue()
                elif self.game_mode == "online_versus":
                    self.particles.emit_text(self.board_x + self.board_w // 2, self.board_y + self.board_h // 2, "¡Sin movimientos!", (255, 100, 100), self.font_large)
                    self._end_game()
                else:
                    self._end_game()

    def _zen_auto_rescue(self):
        row_counts = [(sum(1 for c in range(BOARD_COLS) if self.board.grid[r][c] is not None), r) for r in range(BOARD_ROWS)]
        row_counts.sort(reverse=True)
        rows_to_clear = [r for count, r in row_counts[:2] if count > 0]

        cleared_coords = []
        for r in rows_to_clear:
            for c in range(BOARD_COLS):
                if self.board.grid[r][c] is not None:
                    cleared_coords.append((c, r))
                    self.board.grid[r][c] = None

        for x, y in cleared_coords:
            self.particles.emit_line(self.board_x, self.board_y, self.cell_size, [(x, y)], (100, 255, 255))

        cx = self.board_x + self.board_w // 2
        cy = self.board_y + self.board_h // 2
        self.particles.emit_text(cx, cy, "✨ ¡Respiro Zen! ✨", (100, 255, 255), self.font_large, duration=1.5)
        self.sound.play("clear")

    def _can_any_piece_fit(self):
        if not self.round_pieces:
            return True
        for piece in self.round_pieces:
            for gy in range(BOARD_ROWS):
                for gx in range(BOARD_COLS):
                    cells = [(gx + cx, gy + cy) for cx, cy in piece.cells]
                    if self.board.is_valid_position(cells):
                        return True
        return False

    def _end_game(self):
        games = self.storage.increment_games_played()
        if games >= 10:
            if self.storage.unlock_achievement("games10"):
                self.screens.show_achievement("10 Partidas")
        self.sound.play("gameover")

        if self.game_mode == "online_versus":
            self.network.send_state(self.board.grid, self.scoring.score, self.scoring.combo, 0, is_alive=False)
            my_name = self.network.players.get(self.network.my_id, "Tú")
            leaderboard = [(my_name, self.scoring.score, True)]
            for r_id, r_data in self.network.get_rivals().items():
                r_name = r_data.get("name", self.network.players.get(r_id, r_id))
                leaderboard.append((r_name, r_data.get("score", 0), False))
            leaderboard.sort(key=lambda x: x[1], reverse=True)
            game_data = {
                "score": self.scoring.score,
                "leaderboard": leaderboard,
                "mode": "online_versus",
                "board": self.board,
            }
        elif self.multiplayer:
            p1_score = self.player1_scoring.score
            p2_score = self.player2_scoring.score
            winner = "Jugador 1" if p1_score > p2_score else "Jugador 2" if p2_score > p1_score else "Empate"
            if winner != "Empate":
                key = "multi_win"
                if self.storage.unlock_achievement(key):
                    self.screens.show_achievement("Multi Champion")
            game_data = {
                "score": max(p1_score, p2_score),
                "mode": "multiplayer",
                "board": self.board,
                "player1_score": p1_score,
                "player2_score": p2_score,
            }
        else:
            prev_hs = self.storage.get_highscore(self.game_mode)
            is_new_hs = (self.scoring.score > prev_hs and self.scoring.score > 0)
            self.storage.set_highscore(self.game_mode, self.scoring.score)
            self._check_achievements()
            game_data = {
                "score": self.scoring.score,
                "mode": self.game_mode,
                "board": self.board,
                "is_new_highscore": is_new_hs,
            }

        self.screens.state = "game_over"
        self.screens.game_data = game_data

    def _check_achievements(self):
        s = self.scoring.score
        if self.scoring.combo >= 5:
            if self.storage.unlock_achievement("combo5"):
                self.screens.show_achievement("Combo x5")
        if s >= 1000:
            if self.storage.unlock_achievement("score1000"):
                self.screens.show_achievement("1000 Puntos")
        if self.game_mode == "zen" and s >= 100:
            if self.storage.unlock_achievement("zen100"):
                self.screens.show_achievement("Zen Master")
        if self.game_mode == "timed" and s >= 200:
            if self.storage.unlock_achievement("timed200"):
                self.screens.show_achievement("Reloj Veloz")

    def _update_timer(self, dt):
        if self.screens.state != "playing":
            return
        if self.game_mode in ("timed", "online_versus"):
            self.timer = max(0.0, self.timer - dt)
            if self.timer <= 0:
                self._end_game()
        elif self.game_mode == "multiplayer":
            self.multi_timer = max(0.0, self.multi_timer - dt)
            if self.multi_timer <= 0:
                self._end_game()

    def run(self):
        self.sound.start_bgm()
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            mx, my = pygame.mouse.get_pos()
            self.returning_pieces = [rp for rp in self.returning_pieces if rp.update(dt)]

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.network.close()
                    running = False
                    break

                elif event.type == pygame.VIDEORESIZE:
                    self.width = max(600, event.w)
                    self.height = max(550, event.h)
                    self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                    self._recalculate_layout()
                    self.screens.on_resize(self.width, self.height)

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        enabled = self.sound.toggle()
                        self.hud_sound_btn.text = "🔊 Sonido: ON [M]" if enabled else "🔇 Sonido: OFF [M]"
                    elif event.key == pygame.K_F11:
                        pygame.display.toggle_fullscreen()

                result = self.screens.handle_event(event, mx, my)

                if result == "quit":
                    self.network.close()
                    running = False
                    break
                elif result in ("start_game", "restart"):
                    self._start_game()
                elif result == "host_game":
                    self.network.start_host()
                elif result == "start_multi_game":
                    self.network.start_game_signal()
                    self.screens.selected_mode = "online_versus"
                    self._start_game()
                elif result == "join_game":
                    self.network.connect(self.screens.input_ip.strip())
                elif result == "cancel_network":
                    self.network.close()
                elif result == "theme_changed":
                    self.current_theme = self.screens.selected_theme
                elif result == "paused":
                    self.screens.game_data = {"board": self.board, "score": self.scoring.score}

                if self.screens.state == "playing":
                    if event.type == pygame.KEYDOWN and event.key in (pygame.K_r, pygame.K_SPACE):
                        if self.dragging:
                            self.dragging.rotate()
                            self._update_preview(mx, my)
                            self.sound.play("rotate")
                        else:
                            idx = self._find_nearest_piece(mx, my)
                            if idx is not None and idx < len(self.round_pieces):
                                self.round_pieces[idx].rotate()
                                self.sound.play("rotate")

                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1:
                            if self.hud_pause_btn.clicked(mx, my):
                                self.screens.state = "pause"
                                self.screens.game_data = {"board": self.board, "score": self.scoring.score}
                                self.sound.play("click")
                                continue
                            elif self.hud_sound_btn.clicked(mx, my):
                                enabled = self.sound.toggle()
                                self.hud_sound_btn.text = "🔊 Sonido: ON [M]" if enabled else "🔇 Sonido: OFF [M]"
                                self.sound.play("click")
                                continue

                            idx = self._find_nearest_piece(mx, my)
                            if idx is not None:
                                self.dragging = self.round_pieces.pop(idx)
                                self.preview_valid = False
                                self.preview_cells = []
                                self.preview_cleared = []
                                self._update_preview(mx, my)
                                self.sound.play("click")
                        elif event.button == 3:
                            if self.dragging:
                                self.dragging.rotate()
                                self._update_preview(mx, my)
                                self.sound.play("rotate")
                            else:
                                idx = self._find_nearest_piece(mx, my)
                                if idx is not None and idx < len(self.round_pieces):
                                    self.round_pieces[idx].rotate()
                                    self.sound.play("rotate")

                    elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                        self._place()

                    elif event.type == pygame.MOUSEMOTION:
                        if self.dragging:
                            self._update_preview(mx, my)

            # Network lobby polling
            if self.screens.state in ("multi_host", "multi_join"):
                if self.network.is_game_started:
                    self.screens.selected_mode = "online_versus"
                    self._start_game()
                elif self.network.status == "error":
                    self.screens.network_status_text = self.network.error_msg or "Error de conexion"

            # Screens update (for background autoplay AI)
            self.screens.update(dt)

            if self.screens.state == "playing":
                self._update_timer(dt)
                self.pulse_timer += dt
                self.playtime_accumulator += dt
                if self.playtime_accumulator >= 1.0:
                    add_sec = int(self.playtime_accumulator)
                    self.storage.increment_stat("total_playtime_seconds", add_sec)
                    self.playtime_accumulator -= add_sec
                if self.shake_time > 0:
                    self.shake_time = max(0.0, self.shake_time - dt)

                if self.game_mode == "online_versus":
                    rivals = self.network.get_rivals()
                    if rivals:
                        all_rivals_dead = all(not r.get("is_alive", True) for r in rivals.values())
                        if all_rivals_dead and not self.round_pieces:
                            self._end_game()

            self.particles.update(dt)
            self._render(mx, my)
            pygame.display.flip()

        self.network.close()
        pygame.quit()
        sys.exit()

    def _render(self, mx, my):
        if self.screens.state == "playing":
            self._draw_game(mx, my)
        elif self.screens.state in ("menu", "mode_select", "multi_menu", "achievements", "theme_select"):
            self.screens.draw(self.screen)
        elif self.screens.state in ("multi_host", "multi_join"):
            lobby_data = {
                "connected_players": self.network.get_connected_players(),
                "is_connected": self.network.is_connected
            }
            self.screens.draw(self.screen, lobby_data)
        elif self.screens.state in ("pause", "game_over"):
            self.screens.draw(self.screen, self.screens.game_data)

    def _draw_game(self, mx, my):
        t = get_theme(self.current_theme)
        self.screen.fill(t["bg"])

        # Screen shake offset
        sx = random.randint(-self.shake_intensity, self.shake_intensity) if self.shake_time > 0 else 0
        sy = random.randint(-self.shake_intensity, self.shake_intensity) if self.shake_time > 0 else 0
        bx = self.board_x + sx
        by = self.board_y + sy

        board_rect = pygame.Rect(bx, by, self.board_w, self.board_h)
        pygame.draw.rect(self.screen, t["board_bg"], board_rect)
        pygame.draw.rect(self.screen, t["board_border"], board_rect, 3)

        # Combo and Fever Mode reactive glowing border
        if self.scoring.combo >= 4:
            fever_pulse = abs(math.sin(self.pulse_timer * 8))
            glow_col = (255, int(130 + 100 * fever_pulse), 20)
            pygame.draw.rect(self.screen, glow_col, board_rect.inflate(8, 8), 4, border_radius=6)
            fever_txt = self.font_medium.render("🔥 FIEBRE x2 🔥", True, (255, 190, 40))
            self.screen.blit(fever_txt, (self.board_x + 180, 50))
        elif self.scoring.combo >= 2:
            r = int(128 + 120 * math.sin(self.pulse_timer * 5))
            g = int(128 + 120 * math.sin(self.pulse_timer * 5 + 2.09))
            b = int(128 + 120 * math.sin(self.pulse_timer * 5 + 4.18))
            pygame.draw.rect(self.screen, (r, g, b), board_rect.inflate(6, 6), 3, border_radius=5)

        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                x = bx + c * self.cell_size
                y = by + r * self.cell_size
                cell_val = self.board.grid[r][c]
                if cell_val:
                    self._draw_bevel_block(self.screen, x, y, self.cell_size - 1, cell_val, radius=4)
                else:
                    pygame.draw.rect(self.screen, t["empty_cell"], (x, y, self.cell_size - 1, self.cell_size - 1), border_radius=3)

        # Ghost clear preview
        if self.preview_valid and self.preview_cleared:
            pulse = int(130 + 75 * math.sin(self.pulse_timer * 12))
            for cx_c, cy_c in self.preview_cleared:
                gx = bx + cx_c * self.cell_size
                gy = by + cy_c * self.cell_size
                gs = pygame.Surface((self.cell_size - 1, self.cell_size - 1), pygame.SRCALPHA)
                gs.fill((255, 245, 110, pulse))
                self.screen.blit(gs, (gx, gy))
                pygame.draw.rect(self.screen, (255, 255, 220), (gx, gy, self.cell_size - 1, self.cell_size - 1), 2, border_radius=3)

        # Draw particles on board
        self.particles.draw(self.screen)

        # Draw placement preview
        for x, y in self.preview_cells:
            px = bx + x * self.cell_size
            py = by + y * self.cell_size
            c = (0, 220, 120, 110) if self.preview_valid else (220, 60, 60, 110)
            s = pygame.Surface((self.cell_size - 2, self.cell_size - 2), pygame.SRCALPHA)
            pygame.draw.rect(s, c, (0, 0, self.cell_size - 2, self.cell_size - 2), border_radius=4)
            self.screen.blit(s, (px, py))

        # Dragging piece with drop shadow & elevation
        if self.dragging:
            ox, oy = self._get_drag_offsets(self.dragging)
            for cx, cy in self.dragging.cells:
                sh_x = mx + cx * self.cell_size - ox + 6
                sh_y = my + cy * self.cell_size - oy + 8
                sh_s = pygame.Surface((self.cell_size - 2, self.cell_size - 2), pygame.SRCALPHA)
                pygame.draw.rect(sh_s, (0, 0, 0, 85), (0, 0, self.cell_size - 2, self.cell_size - 2), border_radius=4)
                self.screen.blit(sh_s, (sh_x, sh_y))
            for cx, cy in self.dragging.cells:
                rx = mx + cx * self.cell_size - ox
                ry = my + cy * self.cell_size - oy - 3
                self._draw_bevel_block(self.screen, rx, ry, self.cell_size - 2, self.dragging.color, radius=4)

        # Draw returning pieces
        for rp in self.returning_pieces:
            rx, ry, psize = rp.get_render_state()
            for cx, cy in rp.piece.cells:
                self._draw_bevel_block(self.screen, int(rx + cx * psize), int(ry + cy * psize), psize, rp.piece.color, radius=3)

        score_label = self.font_medium.render("Puntaje", True, t["text"])
        self.screen.blit(score_label, (self.board_x, 15))
        score_val = self.font_large.render(str(self.scoring.score), True, t["highlight"])
        self.screen.blit(score_val, (self.board_x, 42))

        if self.scoring.combo > 1:
            combo_text = self.font_medium.render(f"Combo x{self.scoring.combo}", True, (255, 150, 50))
            self.screen.blit(combo_text, (self.board_x + 180, 25))

        if self.game_mode in ("timed", "online_versus"):
            label = "⏱ " if self.game_mode == "timed" else "⚔ VS "
            timer_text = self.font_large.render(f"{label}{int(self.timer)}s", True, (255, 100, 100))
            self.screen.blit(timer_text, (self.board_x + 320, 15))
        elif self.game_mode == "multiplayer":
            player_text = self.font_medium.render(f"Jugador {self.current_player}", True, t["highlight"])
            self.screen.blit(player_text, (self.board_x + 200, 15))
            timer_text = self.font_large.render(f"{int(self.multi_timer)}s", True, (255, 100, 100))
            self.screen.blit(timer_text, (self.board_x + 380, 15))

        # Bottom HUD buttons
        p_hover = self.hud_pause_btn.update(mx, my)
        s_hover = self.hud_sound_btn.update(mx, my)
        self.hud_pause_btn.draw(self.screen)
        self.hud_sound_btn.draw(self.screen)

        # Interactive cursor management
        piece_hover = bool(self.round_pieces)
        try:
            if self.dragging:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZEALL)
            elif p_hover or s_hover or piece_hover:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
            else:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        except Exception:
            pass

        # Sidebar Header
        sidebar_label = self.font_medium.render("Piezas", True, t["text"])
        self.screen.blit(sidebar_label, (self.sidebar_x + self.sidebar_w // 2 - sidebar_label.get_width() // 2, max(60, self.board_y - 20)))

        center_x = self.sidebar_x + self.sidebar_w // 2
        is_versus = (self.game_mode == "online_versus")
        slot_spacing = 75 if is_versus else int(self.cell_size * 2.2)
        slot_start_y = max(100, self.board_y + 30) if is_versus else max(120, self.board_y + 45)
        slot_w, slot_h = (110, 68) if is_versus else (130, int(self.cell_size * 1.8))

        for i in range(3):
            cy = slot_start_y + i * slot_spacing
            slot_rect = pygame.Rect(center_x - slot_w // 2, cy - slot_h // 2, slot_w, slot_h)
            pygame.draw.rect(self.screen, t["empty_cell"], slot_rect, border_radius=8)
            pygame.draw.rect(self.screen, t["board_border"], slot_rect, 1, border_radius=8)

        positions = self._get_sidebar_piece_positions()
        for i, piece in enumerate(self.round_pieces):
            ox, oy, psize = positions[i]
            for cx, cy in piece.cells:
                rx = ox + cx * psize
                ry = oy + cy * psize
                self._draw_bevel_block(self.screen, rx, ry, psize - 2, piece.color, radius=3)

        if not is_versus:
            rotate_hint = self.font_small.render("Clic Der. / [R]: Rotar", True, (160, 160, 185))
            self.screen.blit(rotate_hint, (self.sidebar_x + self.sidebar_w // 2 - rotate_hint.get_width() // 2, slot_start_y + 3 * slot_spacing - 10))

        # Real-time rival mini board rendering for online versus mode
        if is_versus:
            rivals = list(self.network.get_rivals().items())
            num_rivals = len(rivals)
            pulse_live = abs(math.sin(self.pulse_timer * 6))
            live_col = (50, int(200 + 55 * pulse_live), 100)

            if num_rivals <= 1:
                rival_card = pygame.Rect(center_x - 85, 335, 170, 220)
                pygame.draw.rect(self.screen, (22, 24, 34), rival_card, border_radius=10)
                pygame.draw.rect(self.screen, (70, 75, 100), rival_card, 1, border_radius=10)

                r_id, r_data = rivals[0] if rivals else (None, {})
                r_name = r_data.get("name", "RIVAL")
                r_score = r_data.get("score", 0)
                r_combo = r_data.get("combo", 0)
                r_grid = r_data.get("grid")
                r_alive = r_data.get("is_alive", True)

                r_title = self.font_small.render(f"👤 {r_name[:8]}", True, (240, 240, 250))
                self.screen.blit(r_title, (center_x - 75, 342))
                live_txt = self.font_small.render("● VIVO", True, live_col)
                self.screen.blit(live_txt, (center_x + 25, 342))

                score_txt = self.font_medium.render(f"{r_score} pts", True, t["highlight"])
                self.screen.blit(score_txt, (center_x - 75, 362))

                if r_combo > 1:
                    r_combo_txt = self.font_small.render(f"x{r_combo}!", True, (255, 140, 20))
                    self.screen.blit(r_combo_txt, (center_x + 35, 365))

                mini_size = 14
                mini_bx = center_x - (BOARD_COLS * mini_size) // 2
                mini_by = 392

                pygame.draw.rect(self.screen, t["board_bg"], (mini_bx - 2, mini_by - 2, BOARD_COLS * mini_size + 4, BOARD_ROWS * mini_size + 4), border_radius=4)

                for mr in range(BOARD_ROWS):
                    for mc in range(BOARD_COLS):
                        mx_pos = mini_bx + mc * mini_size
                        my_pos = mini_by + mr * mini_size
                        cell_c = r_grid[mr][mc] if r_grid and mr < len(r_grid) and mc < len(r_grid[mr]) else None
                        if cell_c:
                            pygame.draw.rect(self.screen, cell_c, (mx_pos, my_pos, mini_size - 1, mini_size - 1), border_radius=2)
                        else:
                            pygame.draw.rect(self.screen, t["empty_cell"], (mx_pos, my_pos, mini_size - 1, mini_size - 1), border_radius=1)

                if not r_alive:
                    block_txt = self.font_small.render("¡BLOQUEADO!", True, (255, 80, 80))
                    self.screen.blit(block_txt, (center_x - block_txt.get_width() // 2, mini_by + BOARD_ROWS * mini_size + 6))
            else:
                card_h = 105 if num_rivals == 2 else 72
                mini_size = 9 if num_rivals == 2 else 6
                start_y = 330

                for idx, (r_id, r_data) in enumerate(rivals[:3]):
                    card_y = start_y + idx * (card_h + 6)
                    r_card = pygame.Rect(center_x - 85, card_y, 170, card_h)
                    pygame.draw.rect(self.screen, (22, 24, 34), r_card, border_radius=8)
                    pygame.draw.rect(self.screen, (60, 65, 85), r_card, 1, border_radius=8)

                    r_name = r_data.get("name", f"Rival {idx+1}")
                    r_score = r_data.get("score", 0)
                    r_combo = r_data.get("combo", 0)
                    r_grid = r_data.get("grid")
                    r_alive = r_data.get("is_alive", True)

                    mini_bx = center_x - 78
                    mini_by = card_y + (card_h - BOARD_ROWS * mini_size) // 2
                    pygame.draw.rect(self.screen, t["board_bg"], (mini_bx - 1, mini_by - 1, BOARD_COLS * mini_size + 2, BOARD_ROWS * mini_size + 2), border_radius=3)
                    for mr in range(BOARD_ROWS):
                        for mc in range(BOARD_COLS):
                            mx_pos = mini_bx + mc * mini_size
                            my_pos = mini_by + mr * mini_size
                            cell_c = r_grid[mr][mc] if r_grid and mr < len(r_grid) and mc < len(r_grid[mr]) else None
                            if cell_c:
                                pygame.draw.rect(self.screen, cell_c, (mx_pos, my_pos, mini_size - 1, mini_size - 1), border_radius=1)
                            else:
                                pygame.draw.rect(self.screen, t["empty_cell"], (mx_pos, my_pos, mini_size - 1, mini_size - 1))

                    info_x = center_x + 10
                    r_lbl = self.font_small.render(r_name[:9], True, (240, 240, 250))
                    self.screen.blit(r_lbl, (info_x, card_y + 4))

                    s_font = self.font_medium if num_rivals == 2 else self.font_small
                    s_lbl = s_font.render(f"{r_score} pts", True, t["highlight"])
                    self.screen.blit(s_lbl, (info_x, card_y + 22))

                    if not r_alive:
                        bl_lbl = self.font_small.render("BLOQUEADO", True, (255, 80, 80))
                        self.screen.blit(bl_lbl, (info_x, card_y + card_h - 18))
                    elif r_combo > 1:
                        cb_lbl = self.font_small.render(f"x{r_combo}!", True, (255, 140, 20))
                        self.screen.blit(cb_lbl, (info_x, card_y + card_h - 18))

        if self.multiplayer:
            p1_label = self.font_small.render(f"P1: {self.player1_scoring.score}", True, (100, 200, 255))
            p2_label = self.font_small.render(f"P2: {self.player2_scoring.score}", True, (255, 150, 100))
            self.screen.blit(p1_label, (self.sidebar_x + 10, self.board_y + self.board_h + 10))
            self.screen.blit(p2_label, (self.sidebar_x + 100, self.board_y + self.board_h + 10))

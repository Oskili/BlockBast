import pygame
import math
from src.ui.widgets import Button, draw_text
from src.config import WINDOW_WIDTH, WINDOW_HEIGHT, GAME_VERSION
from src.systems.themes import THEMES, get_theme
from src.systems.network import get_local_ip
from src.systems.updater import AutoUpdater
from src.core.bot import BackgroundAutoGame


class ScreenManager:
    def __init__(self, storage, width=WINDOW_WIDTH, height=WINDOW_HEIGHT):
        self.storage = storage
        self.width = width
        self.height = height
        self.state = "menu"
        self.selected_mode = "classic"
        self.selected_theme = storage.get_theme()
        self.font_large = pygame.font.SysFont("Segoe UI", 38, bold=True)
        self.font_medium = pygame.font.SysFont("Segoe UI", 22, bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI", 16)
        self.buttons = {}
        self.theme_card_rects = {}
        self.achievement_popup = None
        self.achievement_timer = 0
        self.game_data = {}
        self.stats_tab = "achievements"
        self.host_ip = get_local_ip()
        self.input_ip = "127.0.0.1"
        self.network_status_text = ""
        self.auto_game = BackgroundAutoGame()
        
        self.updater = AutoUpdater()
        self.updater.check_async()
        self.update_badge_rect = None

        self._rebuild_all_ui()

    def _cx(self):
        return self.width // 2

    def _cy(self):
        return self.height // 2

    def on_resize(self, width, height):
        self.width = width
        self.height = height
        self._rebuild_all_ui()

    def _rebuild_all_ui(self):
        cx = self._cx()
        cy = self._cy()
        self.tab_achievements_btn = Button(cx - 210, 60, 200, 38, "🏆 Logros", self.font_small, (45, 55, 75))
        self.tab_stats_btn = Button(cx + 10, 60, 200, 38, "📊 Estadísticas", self.font_small, (45, 55, 75))
        self._build_menu()
        self._build_mode_select()
        self._build_multi_menu()
        self._build_multi_host()
        self._build_multi_join()
        self._build_pause()
        self._build_game_over()
        self._build_achievements()
        self._build_theme_select()

    def _build_menu(self):
        cx = self._cx()
        cy = self._cy()
        start_y = max(180, cy - 100)
        self.buttons["menu"] = [
            Button(cx - 150, start_y, 300, 52, "Jugar", self.font_medium, (50, 125, 75)),
            Button(cx - 150, start_y + 70, 300, 52, "Logros y Estadísticas", self.font_medium, (65, 75, 115)),
            Button(cx - 150, start_y + 140, 300, 52, "Temas", self.font_medium, (90, 65, 125)),
            Button(cx - 150, start_y + 210, 300, 52, "Salir", self.font_medium, (125, 45, 45)),
        ]

    def _build_mode_select(self):
        cx = self._cx()
        cy = self._cy()
        start_y = max(140, cy - 140)
        self.buttons["mode_select"] = [
            Button(cx - 150, start_y, 300, 50, "Clasico", self.font_medium, (50, 125, 75)),
            Button(cx - 150, start_y + 65, 300, 50, "Contrarreloj (120s)", self.font_medium, (160, 105, 35)),
            Button(cx - 150, start_y + 130, 300, 50, "Zen", self.font_medium, (60, 115, 155)),
            Button(cx - 150, start_y + 195, 300, 50, "Multijugador", self.font_medium, (135, 65, 135)),
            Button(cx - 150, start_y + 270, 300, 48, "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_multi_menu(self):
        cx = self._cx()
        cy = self._cy()
        start_y = max(150, cy - 120)
        self.buttons["multi_menu"] = [
            Button(cx - 150, start_y, 300, 50, "Crear Sala (Host)", self.font_medium, (50, 125, 75)),
            Button(cx - 150, start_y + 65, 300, 50, "Unirse a Sala", self.font_medium, (60, 115, 155)),
            Button(cx - 150, start_y + 130, 300, 50, "Pass & Play (Local)", self.font_medium, (135, 65, 135)),
            Button(cx - 150, start_y + 220, 300, 48, "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_multi_host(self):
        cx = self._cx()
        self.buttons["multi_host"] = [
            Button(cx - 150, min(self.height - 140, 405), 300, 52, "▶ INICIAR PARTIDA", self.font_medium, (50, 125, 75)),
            Button(cx - 150, min(self.height - 75, 470), 300, 44, "Cancelar", self.font_medium, (125, 45, 45)),
        ]

    def _build_multi_join(self):
        cx = self._cx()
        cy = self._cy()
        start_y = max(240, cy - 30)
        self.buttons["multi_join"] = [
            Button(cx - 150, start_y, 300, 52, "Conectar", self.font_medium, (50, 125, 75)),
            Button(cx - 150, start_y + 70, 300, 48, "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_pause(self):
        cx = self._cx()
        cy = self._cy()
        self.buttons["pause"] = [
            Button(cx - 140, cy - 30, 280, 52, "Continuar", self.font_medium, (50, 125, 75)),
            Button(cx - 140, cy + 40, 280, 52, "Menu Principal", self.font_medium, (85, 85, 100)),
        ]

    def _build_game_over(self):
        cx = self._cx()
        cy = self._cy()
        start_y = min(self.height - 130, cy + 120)
        self.buttons["game_over"] = [
            Button(cx - 140, start_y, 280, 48, "Jugar de Nuevo", self.font_medium, (50, 125, 75)),
            Button(cx - 140, start_y + 58, 280, 46, "Menu Principal", self.font_medium, (85, 85, 100)),
        ]

    def _build_achievements(self):
        cx = self._cx()
        self.buttons["achievements"] = [
            Button(cx - 150, self.height - 65, 300, 48, "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_theme_select(self):
        cx = self._cx()
        self.buttons["theme_select"] = [
            Button(cx - 150, self.height - 65, 300, 48, "Volver", self.font_medium, (85, 85, 100)),
        ]

    def update(self, dt):
        if self.state in ("menu", "mode_select", "multi_menu", "multi_host", "multi_join", "achievements", "theme_select"):
            self.auto_game.update(dt, self.selected_theme)

    def handle_event(self, event, mx, my):
        if self.state == "multi_join" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.input_ip = self.input_ip[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return "join_game"
            elif event.unicode and (event.unicode.isdigit() or event.unicode in ".:abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"):
                if len(self.input_ip) < 30:
                    self.input_ip += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == "menu":
                if self.update_badge_rect and self.update_badge_rect.collidepoint(mx, my):
                    self.updater.start_download_and_install()
                    return None

            if self.state == "theme_select":
                for key, rect in self.theme_card_rects.items():
                    if rect.collidepoint(mx, my):
                        self.selected_theme = key
                        self.storage.set_theme(key)
                        return "theme_changed"
            elif self.state == "achievements":
                if self.tab_achievements_btn.clicked(mx, my):
                    self.stats_tab = "achievements"
                    return None
                elif self.tab_stats_btn.clicked(mx, my):
                    self.stats_tab = "stats"
                    return None
            return self._handle_click(mx, my)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if self.state == "playing":
                    self.state = "pause"
                    return "paused"
                elif self.state == "pause":
                    self.state = "playing"
                    return "resumed"
        return None

    def _handle_click(self, mx, my):
        btns = self.buttons.get(self.state, [])
        for btn in btns:
            if btn.clicked(mx, my):
                return self._on_button(self.state, btn.text)
        return None

    def _on_button(self, state, text):
        if state == "menu":
            if text == "Jugar":
                self.state = "mode_select"
            elif text in ("Logros", "Logros y Estadísticas"):
                self.state = "achievements"
            elif text == "Temas":
                self.state = "theme_select"
            elif text == "Salir":
                return "quit"
        elif state == "mode_select":
            if text == "Volver":
                self.state = "menu"
            elif text == "Multijugador":
                self.state = "multi_menu"
            elif text == "Clasico":
                self.selected_mode = "classic"
                self.state = "playing"
                return "start_game"
            elif text.startswith("Contrarreloj"):
                self.selected_mode = "timed"
                self.state = "playing"
                return "start_game"
            elif text == "Zen":
                self.selected_mode = "zen"
                self.state = "playing"
                return "start_game"
        elif state == "multi_menu":
            if text == "Crear Sala (Host)":
                self.state = "multi_host"
                self.network_status_text = ""
                return "host_game"
            elif text == "Unirse a Sala":
                self.state = "multi_join"
                self.network_status_text = ""
            elif text == "Pass & Play (Local)":
                self.selected_mode = "multiplayer"
                self.state = "playing"
                return "start_game"
            elif text == "Volver":
                self.state = "mode_select"
        elif state == "multi_host":
            if text.startswith("▶ INICIAR"):
                return "start_multi_game"
            elif text == "Cancelar":
                self.state = "multi_menu"
                return "cancel_network"
        elif state == "multi_join":
            if text == "Conectar":
                return "join_game"
            elif text == "Volver":
                self.state = "multi_menu"
                return "cancel_network"
        elif state == "pause":
            if text == "Continuar":
                self.state = "playing"
                return "resumed"
            elif text == "Menu Principal":
                self.state = "menu"
        elif state == "game_over":
            if text == "Jugar de Nuevo":
                if self.selected_mode == "online_versus":
                    self.state = "multi_menu"
                else:
                    self.state = "playing"
                    return "restart"
            elif text == "Menu Principal":
                self.state = "menu"
        elif state == "achievements":
            if text == "Volver":
                self.state = "menu"
        elif state == "theme_select":
            if text == "Volver":
                self.state = "menu"
        return None

    def update_buttons(self, mx, my):
        any_hover = False
        btns = self.buttons.get(self.state, [])
        for btn in btns:
            if btn.update(mx, my):
                any_hover = True

        if self.state == "theme_select":
            for rect in self.theme_card_rects.values():
                if rect.collidepoint(mx, my):
                    any_hover = True

        if self.state == "menu" and self.update_badge_rect and self.update_badge_rect.collidepoint(mx, my):
            any_hover = True

        try:
            cursor = pygame.SYSTEM_CURSOR_HAND if any_hover else pygame.SYSTEM_CURSOR_ARROW
            pygame.mouse.set_cursor(cursor)
        except Exception:
            pass

    def draw(self, surface, game_data=None):
        t = get_theme(self.selected_theme)
        
        if self.state in ("menu", "mode_select", "multi_menu", "multi_host", "multi_join", "achievements", "theme_select"):
            self.auto_game.draw(surface, self.width, self.height)
        else:
            surface.fill(t["bg"])

        mx, my = pygame.mouse.get_pos()
        self.update_buttons(mx, my)

        if self.state == "menu":
            self._draw_menu(surface, t)
        elif self.state == "mode_select":
            self._draw_mode_select(surface, t)
        elif self.state == "multi_menu":
            self._draw_multi_menu(surface, t)
        elif self.state == "multi_host":
            self._draw_multi_host(surface, t, game_data)
        elif self.state == "multi_join":
            self._draw_multi_join(surface, t, game_data)
        elif self.state == "pause":
            self._draw_pause(surface, game_data, t)
        elif self.state == "game_over":
            self._draw_game_over(surface, game_data, t)
        elif self.state == "achievements":
            self._draw_achievements(surface, t)
        elif self.state == "theme_select":
            self._draw_theme_select(surface, t)

        if self.achievement_popup and pygame.time.get_ticks() < self.achievement_timer:
            self._draw_popup(surface)
        elif self.achievement_popup:
            self.achievement_popup = None

    def _draw_menu(self, surface, t):
        cx = self._cx()
        cy = self._cy()
        title_y = max(60, cy - 180)
        draw_text(surface, "BLOCK BLAST", self.font_large, t["highlight"], cx, title_y, shadow=True)
        draw_text(surface, "Selecciona una opcion para comenzar", self.font_small, (220, 225, 240), cx, title_y + 50)
        
        for btn in self.buttons["menu"]:
            btn.draw(surface)

        # Version label at bottom right
        ver_text = self.font_small.render(f"v{GAME_VERSION}", True, (130, 135, 150))
        surface.blit(ver_text, (self.width - ver_text.get_width() - 15, self.height - 25))

        # Update notification banner if available
        if self.updater.update_available:
            badge_w, badge_h = 360, 36
            badge_y = 15
            self.update_badge_rect = pygame.Rect(cx - badge_w // 2, badge_y, badge_w, badge_h)

            if self.updater.is_downloading:
                pygame.draw.rect(surface, (25, 30, 45), self.update_badge_rect, border_radius=8)
                pygame.draw.rect(surface, (70, 140, 200), self.update_badge_rect, 1, border_radius=8)
                fill_w = int((badge_w - 4) * self.updater.download_progress)
                if fill_w > 0:
                    pygame.draw.rect(surface, (40, 130, 75), (self.update_badge_rect.x + 2, self.update_badge_rect.y + 2, fill_w, badge_h - 4), border_radius=6)
                pct = int(self.updater.download_progress * 100)
                draw_text(surface, f"Descargando v{self.updater.latest_version}... {pct}%", self.font_small, (255, 255, 255), cx, badge_y + 8)
            else:
                pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.006))
                pygame.draw.rect(surface, (25, 75, 45), self.update_badge_rect, border_radius=8)
                pygame.draw.rect(surface, (80, pulse, 120), self.update_badge_rect, 2, border_radius=8)
                draw_text(surface, f"🚀 ¡Nueva versión v{self.updater.latest_version}! Clic para actualizar", self.font_small, (255, 255, 255), cx, badge_y + 8)
        elif self.updater.status_message:
            draw_text(surface, self.updater.status_message, self.font_small, (150, 160, 180), cx, 20)

    def _draw_mode_select(self, surface, t):
        cy = self._cy()
        title_y = max(45, cy - 210)
        draw_text(surface, "Modos de Juego", self.font_large, t["highlight"], self._cx(), title_y, shadow=True)
        for btn in self.buttons["mode_select"]:
            btn.draw(surface)

    def _draw_multi_menu(self, surface, t):
        cy = self._cy()
        title_y = max(45, cy - 200)
        draw_text(surface, "Multijugador", self.font_large, t["highlight"], self._cx(), title_y, shadow=True)
        draw_text(surface, "Juega en tiempo real por LAN/Online (2 a 4+ jugadores)", self.font_small, (200, 205, 220), self._cx(), title_y + 45)
        for btn in self.buttons["multi_menu"]:
            btn.draw(surface)

    def _draw_multi_host(self, surface, t, game_data=None):
        cx = self._cx()
        draw_text(surface, "Sala Multijugador (Host)", self.font_large, t["highlight"], cx, 30, shadow=True)

        draw_text(surface, "TU DIRECCIÓN IP PARA COMPARTIR", self.font_small, (180, 190, 215), cx, 70)
        ip_box = pygame.Rect(cx - 160, 90, 320, 44)
        pygame.draw.rect(surface, (25, 30, 45), ip_box, border_radius=10)
        pygame.draw.rect(surface, t["highlight"], ip_box, 1, border_radius=10)
        ip_txt = self.font_medium.render(self.host_ip, True, (255, 255, 255))
        surface.blit(ip_txt, (cx - ip_txt.get_width() // 2, ip_box.centery - ip_txt.get_height() // 2))

        # Connected Players Card
        players = (game_data or {}).get("connected_players", [("p1", "Jugador 1 (Tú)")])
        p_card = pygame.Rect(cx - 180, 145, 360, 220)
        pygame.draw.rect(surface, (20, 22, 32), p_card, border_radius=12)
        pygame.draw.rect(surface, (55, 60, 80), p_card, 1, border_radius=12)

        draw_text(surface, f"JUGADORES CONECTADOS ({len(players)}/4)", self.font_small, t["highlight"], cx, 160)

        for i, (pid, pname) in enumerate(players[:4]):
            py = 185 + i * 38
            slot_rect = pygame.Rect(cx - 160, py, 320, 32)
            is_me = (pid == "p1")
            pygame.draw.rect(surface, (30, 45, 60) if is_me else (28, 32, 45), slot_rect, border_radius=6)
            pygame.draw.rect(surface, (70, 140, 200) if is_me else (50, 55, 75), slot_rect, 1, border_radius=6)

            tag = " (Anfitrión - Tú)" if is_me else " (Conectado ✓)"
            p_surf = self.font_small.render(f"●  {pname}{tag}", True, (255, 255, 255) if is_me else (210, 215, 230))
            surface.blit(p_surf, (cx - p_surf.get_width() // 2, slot_rect.centery - p_surf.get_height() // 2))

        start_btn = self.buttons["multi_host"][0]
        if len(players) >= 2:
            start_btn.bg_color = (40, 140, 70)
            start_btn.text = f"▶ INICIAR ({len(players)} JUGADORES)"
        else:
            start_btn.bg_color = (55, 60, 75)
            start_btn.text = "Esperando rivales..."
            pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.006))
            draw_text(surface, "Esperando al menos 1 jugador más...", self.font_small, (100, pulse, 255), cx, 345)

        for btn in self.buttons["multi_host"]:
            btn.draw(surface)

    def _draw_multi_join(self, surface, t, game_data=None):
        cx = self._cx()
        draw_text(surface, "Unirse a Sala", self.font_large, t["highlight"], cx, 50, shadow=True)

        is_connected = (game_data or {}).get("is_connected", False)
        players = (game_data or {}).get("connected_players", [])

        if is_connected:
            card_rect = pygame.Rect(cx - 180, 120, 360, 220)
            pygame.draw.rect(surface, (20, 24, 35), card_rect, border_radius=12)
            pygame.draw.rect(surface, (50, 200, 120), card_rect, 2, border_radius=12)

            draw_text(surface, "✓ ¡CONECTADO A LA SALA!", self.font_medium, (50, 255, 120), cx, 140)
            draw_text(surface, f"Jugadores en la partida: {len(players)}", self.font_small, (220, 220, 240), cx, 175)

            for i, (pid, pname) in enumerate(players[:4]):
                py = 205 + i * 28
                draw_text(surface, f"● {pname}", self.font_small, (200, 210, 230), cx, py)

            pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.006))
            draw_text(surface, "Esperando que el anfitrión inicie...", self.font_medium, (255, pulse, 80), cx, 305)

            self.buttons["multi_join"][1].draw(surface)
        else:
            draw_text(surface, "Ingresa la IP del anfitrión para unirte a la partida:", self.font_small, (200, 205, 220), cx, 95)

            draw_text(surface, "DIRECCIÓN IP DEL ANFITRIÓN", self.font_small, (160, 170, 195), cx, 135)
            input_box = pygame.Rect(cx - 160, 155, 320, 54)
            pygame.draw.rect(surface, (22, 26, 38), input_box, border_radius=10)
            pygame.draw.rect(surface, (70, 120, 200), input_box, 2, border_radius=10)

            cursor_blink = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
            if self.input_ip:
                txt_surf = self.font_medium.render(f"{self.input_ip}{cursor_blink}", True, (255, 255, 255))
                surface.blit(txt_surf, (cx - txt_surf.get_width() // 2, input_box.centery - txt_surf.get_height() // 2))
            else:
                if cursor_blink:
                    c_surf = self.font_medium.render("|", True, (255, 255, 255))
                    surface.blit(c_surf, (cx - c_surf.get_width() // 2, input_box.centery - c_surf.get_height() // 2))
                else:
                    ph_surf = self.font_small.render("Ej: 192.168.1.5", True, (90, 100, 120))
                    surface.blit(ph_surf, (cx - ph_surf.get_width() // 2, input_box.centery - ph_surf.get_height() // 2))

            if self.network_status_text:
                draw_text(surface, self.network_status_text, self.font_small, (255, 100, 100), cx, 225)

            for btn in self.buttons["multi_join"]:
                btn.draw(surface)

    def _draw_pause(self, surface, game_data, t):
        if game_data:
            self._draw_game_preview(surface, game_data, t)
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))

        cx = self._cx()
        cy = self._cy()
        modal_rect = pygame.Rect(cx - 180, cy - 140, 360, 280)
        pygame.draw.rect(surface, (25, 25, 35), modal_rect, border_radius=14)
        pygame.draw.rect(surface, t["highlight"], modal_rect, 2, border_radius=14)

        draw_text(surface, "PAUSA", self.font_large, t["highlight"], cx, cy - 105, shadow=True)
        draw_text(surface, "Partida en pausa", self.font_small, (180, 180, 190), cx, cy - 55)
        for btn in self.buttons["pause"]:
            btn.draw(surface)

    def _draw_game_over(self, surface, game_data, t):
        if game_data:
            self._draw_game_preview(surface, game_data, t)
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))

        cx = self._cx()
        cy = self._cy()
        mode = (game_data or {}).get("mode", "classic")

        if mode == "online_versus":
            modal_rect = pygame.Rect(cx - 210, max(30, cy - 260), 420, 520)
            pygame.draw.rect(surface, (22, 24, 36), modal_rect, border_radius=16)
            pygame.draw.rect(surface, t["highlight"], modal_rect, 2, border_radius=16)

            draw_text(surface, "⚔ RESULTADOS VERSUS ⚔", self.font_large, t["highlight"], cx, modal_rect.y + 25, shadow=True)

            all_scores = (game_data or {}).get("leaderboard", [])
            medals = ["🥇 1º", "🥈 2º", "🥉 3º", "🎖 4º", "🎖 5º"]
            rank_colors = [(255, 215, 0), (200, 210, 225), (205, 127, 50), (180, 180, 190), (180, 180, 190)]

            for idx, (pname, pscore, is_me) in enumerate(all_scores[:4]):
                ry = modal_rect.y + 75 + idx * 68
                row_rect = pygame.Rect(cx - 185, ry, 370, 58)
                row_bg = (40, 55, 75) if is_me else (28, 30, 42)
                border_c = t["highlight"] if is_me else (55, 60, 75)

                pygame.draw.rect(surface, row_bg, row_rect, border_radius=10)
                pygame.draw.rect(surface, border_c, row_rect, 2 if is_me else 1, border_radius=10)

                medal = medals[idx] if idx < len(medals) else f"{idx+1}º"
                m_col = rank_colors[idx] if idx < len(rank_colors) else (200, 200, 200)

                draw_text(surface, medal, self.font_medium, m_col, cx - 145, ry + 16)
                me_tag = " (Tú)" if is_me else ""
                draw_text(surface, f"{pname}{me_tag}", self.font_medium, (255, 255, 255) if is_me else (210, 215, 230), cx - 20, ry + 16)
                draw_text(surface, f"{pscore} pts", self.font_large, t["highlight"] if idx == 0 else (240, 240, 250), cx + 125, ry + 12)

            for btn in self.buttons["game_over"]:
                btn.draw(surface)
        else:
            modal_rect = pygame.Rect(cx - 200, max(40, cy - 220), 400, 430)
            pygame.draw.rect(surface, (25, 25, 35), modal_rect, border_radius=16)
            pygame.draw.rect(surface, (60, 60, 80), modal_rect, 2, border_radius=16)

            draw_text(surface, "FIN DEL JUEGO", self.font_large, (255, 80, 80), cx, modal_rect.y + 25, shadow=True)

            if game_data:
                if mode == "multiplayer":
                    p1 = game_data.get("player1_score", 0)
                    p2 = game_data.get("player2_score", 0)
                    winner = "¡Jugador 1 gana!" if p1 > p2 else "¡Jugador 2 gana!" if p2 > p1 else "¡Empate!"
                    draw_text(surface, winner, self.font_medium, t["highlight"], cx, modal_rect.y + 80)
                    draw_text(surface, f"P1: {p1}   vs   P2: {p2}", self.font_medium, (220, 220, 220), cx, modal_rect.y + 130)
                else:
                    score = game_data.get("score", 0)
                    hs = self.storage.get_highscore(mode)
                    is_new_hs = game_data.get("is_new_highscore", False) or (score > 0 and score >= hs)

                    if is_new_hs:
                        badge_rect = pygame.Rect(cx - 110, modal_rect.y + 75, 220, 32)
                        pygame.draw.rect(surface, (200, 140, 20), badge_rect, border_radius=8)
                        draw_text(surface, "★ ¡NUEVO RECORD! ★", self.font_small, (255, 255, 255), cx, modal_rect.y + 82)
                        draw_text(surface, f"Puntaje: {score}", self.font_large, (255, 220, 50), cx, modal_rect.y + 130)
                        draw_text(surface, f"Mejor Marca: {hs}", self.font_small, (180, 180, 180), cx, modal_rect.y + 185)
                    else:
                        draw_text(surface, "Puntaje", self.font_small, (180, 180, 180), cx, modal_rect.y + 85)
                        draw_text(surface, f"{score}", self.font_large, t["highlight"], cx, modal_rect.y + 115)
                        draw_text(surface, f"Record Actual: {hs}", self.font_small, (180, 180, 180), cx, modal_rect.y + 175)

            for btn in self.buttons["game_over"]:
                btn.draw(surface)

    def _draw_achievements(self, surface, t):
        draw_text(surface, "Logros y Estadísticas", self.font_large, t["highlight"], self._cx(), 20, shadow=True)
        
        mx, my = pygame.mouse.get_pos()
        self.tab_achievements_btn.bg_color = (40, 75, 115) if self.stats_tab == "achievements" else (25, 30, 42)
        self.tab_stats_btn.bg_color = (40, 75, 115) if self.stats_tab == "stats" else (25, 30, 42)
        
        self.tab_achievements_btn.update(mx, my)
        self.tab_stats_btn.update(mx, my)
        self.tab_achievements_btn.draw(surface)
        self.tab_stats_btn.draw(surface)

        cx = self._cx()

        if self.stats_tab == "achievements":
            achievements = [
                ("first_line", "Primera Linea", "Elimina tu primera fila o columna"),
                ("combo5", "Combo x5", "Encadena 5 jugadas seguidas con lineas"),
                ("score1000", "1000 Puntos", "Alcanza 1000 puntos en una partida"),
                ("games10", "10 Partidas", "Juega un total de 10 partidas"),
                ("zen100", "Zen Master", "Alcanza 100 puntos en Modo Zen"),
                ("timed200", "Reloj Veloz", "Alcanza 200 puntos en Contrarreloj"),
                ("multi_win", "Campeon Multijugador", "Gana una partida multijugador"),
            ]
            y = 105
            for key, name, desc in achievements:
                if y + 54 > self.height - 70:
                    break
                unlocked = self.storage.get_achievement(key)
                card_rect = pygame.Rect(cx - 210, y, 420, 50)
                card_bg = (35, 45, 40) if unlocked else (25, 25, 35)
                border_c = t["highlight"] if unlocked else (55, 55, 70)
                pygame.draw.rect(surface, card_bg, card_rect, border_radius=8)
                pygame.draw.rect(surface, border_c, card_rect, 1 if not unlocked else 2, border_radius=8)

                badge = "[ Desbloqueado ]" if unlocked else "[ Bloqueado ]"
                name_color = (255, 255, 255) if unlocked else (160, 160, 170)

                name_txt = self.font_small.render(f"{name}  {badge}", True, name_color)
                surface.blit(name_txt, (cx - 195, y + 6))
                desc_txt = self.font_small.render(desc, True, (140, 145, 160))
                surface.blit(desc_txt, (cx - 195, y + 26))
                y += 54
        else:
            stats = self.storage.get_stats()
            sec = stats.get("total_playtime_seconds", 0)
            hours = int(sec // 3600)
            mins = int((sec % 3600) // 60)
            secs = int(sec % 60)
            time_str = f"{hours}h {mins}m" if hours > 0 else f"{mins}m {secs}s"

            cards = [
                ("🎮 Partidas Jugadas", str(self.storage.get_games_played()), "Total acumulado", t["highlight"]),
                ("🧩 Piezas Colocadas", f"{stats.get('total_pieces_placed', 0):,}", "Piezas en tablero", (100, 200, 255)),
                ("⚡ Líneas Despejadas", f"{stats.get('total_lines_cleared', 0):,}", "Filas y columnas", (255, 200, 50)),
                ("🔥 Mayor Combo", f"x{stats.get('max_combo', 0)}", "Récord en racha", (255, 120, 50)),
                ("⏱ Tiempo Jugado", time_str, "Tiempo en partida", (120, 255, 150)),
                ("🏆 Puntos Totales", f"{stats.get('total_score', 0):,}", "Suma histórica", (255, 220, 100)),
            ]

            card_w, card_h = 205, 115
            for idx, (title, val_str, subtitle, val_color) in enumerate(cards):
                col = idx % 2
                row = idx // 2
                x = cx - 215 + col * 225
                y = 115 + row * 125

                card_rect = pygame.Rect(x, y, card_w, card_h)
                pygame.draw.rect(surface, (25, 27, 38), card_rect, border_radius=12)
                pygame.draw.rect(surface, (55, 60, 80), card_rect, 1, border_radius=12)

                t_surf = self.font_small.render(title, True, (210, 215, 230))
                surface.blit(t_surf, (x + 15, y + 12))

                v_surf = self.font_large.render(val_str, True, val_color)
                surface.blit(v_surf, (x + 15, y + 38))

                s_surf = self.font_small.render(subtitle, True, (140, 145, 160))
                surface.blit(s_surf, (x + 15, y + 84))

        for btn in self.buttons["achievements"]:
            btn.draw(surface)

    def _draw_theme_select(self, surface, t):
        draw_text(surface, "Seleccionar Tema", self.font_large, t["highlight"], self._cx(), 30, shadow=True)
        draw_text(surface, "Haz clic en una tarjeta para activar el tema", self.font_small, (190, 195, 210), self._cx(), 72)

        cx = self._cx()
        y = 100
        self.theme_card_rects = {}
        for key, theme in THEMES.items():
            if y + 80 > self.height - 70:
                break
            card_rect = pygame.Rect(cx - 200, y, 400, 74)
            self.theme_card_rects[key] = card_rect
            is_active = (key == self.selected_theme)

            card_bg = (35, 40, 55) if is_active else (20, 20, 30)
            border_c = t["highlight"] if is_active else (55, 60, 75)
            border_w = 2 if is_active else 1

            pygame.draw.rect(surface, card_bg, card_rect, border_radius=10)
            pygame.draw.rect(surface, border_c, card_rect, border_w, border_radius=10)

            title_color = t["highlight"] if is_active else (240, 240, 240)
            status = "✓ ACTIVO" if is_active else ""
            name_surf = self.font_medium.render(f"{theme['name']}  {status}", True, title_color)
            surface.blit(name_surf, (cx - 180, y + 6))

            for i, (pk, pc) in enumerate(list(theme["pieces"].items())[:7]):
                px = cx - 180 + i * 48
                py = y + 38
                pygame.draw.rect(surface, pc, (px, py, 38, 24), border_radius=4)
                pygame.draw.rect(surface, (255, 255, 255, 60), (px, py, 38, 24), 1, border_radius=4)

            y += 82

        for btn in self.buttons["theme_select"]:
            btn.draw(surface)

    def _draw_game_preview(self, surface, game_data, t):
        board = game_data.get("board")
        if not board:
            return
        from src.config import BOARD_ROWS, BOARD_COLS
        cell_size = min(self.width // (BOARD_COLS + 4), (self.height - 150) // BOARD_ROWS, 50)
        bw = BOARD_COLS * cell_size
        bh = BOARD_ROWS * cell_size
        bx = (self.width - bw) // 2
        by = (self.height - bh) // 2
        board_rect = pygame.Rect(bx, by, bw, bh)
        pygame.draw.rect(surface, t["board_bg"], board_rect, border_radius=6)
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                x = bx + c * cell_size
                y = by + r * cell_size
                color = board.grid[r][c] if board.grid[r][c] else t["empty_cell"]
                pygame.draw.rect(surface, color, (x, y, cell_size - 1, cell_size - 1), border_radius=3)

    def show_achievement(self, name):
        self.achievement_popup = name
        self.achievement_timer = pygame.time.get_ticks() + 3000

    def _draw_popup(self, surface):
        w, h = 340, 56
        x = self._cx() - w // 2
        y = self.height - 75
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, (30, 85, 45), rect, border_radius=10)
        pygame.draw.rect(surface, (75, 210, 105), rect, 2, border_radius=10)
        draw_text(surface, f"★ ¡Logro Desbloqueado!: {self.achievement_popup}", self.font_small, (255, 255, 255), self._cx(), y + 18)

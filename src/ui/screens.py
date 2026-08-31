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
        self.buttons = {}
        self.theme_card_rects = {}
        self.achievement_popup = None
        self.achievement_timer = 0
        self.game_data = {}
        self.stats_tab = "achievements"
        self.host_ip = get_local_ip()
        self.input_ip = "127.0.0.1"
        self.network_status_text = ""
        self.is_connected = False
        self.lan_room_rects = {}
        self.auto_game = BackgroundAutoGame()
        
        self.updater = AutoUpdater()
        self.updater.check_async()
        self.update_badge_rect = None
        self.changelog_version_idx = 0
        self.changelog_btn_rect = None

        self._rebuild_all_ui()

    def _cx(self):
        return self.width // 2

    def _cy(self):
        return self.height // 2

    def on_resize(self, width, height):
        self.width = width
        self.height = height
        self._rebuild_all_ui()

    def _rebuild_fonts(self):
        self.ui_scale = max(0.85, min(self.width / 760.0, self.height / 645.0))
        scale = self.ui_scale
        self.font_title = pygame.font.SysFont("Segoe UI", max(28, int(38 * scale)), bold=True)
        self.font_large = pygame.font.SysFont("Segoe UI", max(22, int(28 * scale)), bold=True)
        self.font_medium = pygame.font.SysFont("Segoe UI", max(16, int(19 * scale)), bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI", max(13, int(15 * scale)))

    def _rebuild_all_ui(self):
        self._rebuild_fonts()
        cx = self._cx()
        scale = self.ui_scale
        tab_w = int(190 * scale)
        tab_h = int(36 * scale)
        self.tab_achievements_btn = Button(cx - tab_w - int(10 * scale), int(60 * scale), tab_w, tab_h, "Logros", self.font_small, (45, 55, 75))
        self.tab_stats_btn = Button(cx + int(10 * scale), int(60 * scale), tab_w, tab_h, "Estadísticas", self.font_small, (45, 55, 75))
        self._build_menu()
        self._build_mode_select()
        self._build_challenge_select()
        self._build_changelog()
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
        scale = self.ui_scale
        card_h = int(410 * scale)
        card_top = cy - card_h // 2 - int(10 * scale)
        btn_w = int(290 * scale)
        btn_h = int(48 * scale)
        btn_spacing = int(58 * scale)
        start_y = card_top + int(120 * scale)
        self.buttons["menu"] = [
            Button(cx - btn_w // 2, start_y, btn_w, btn_h, "Jugar", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, start_y + btn_spacing, btn_w, btn_h, "Logros y Estadísticas", self.font_medium, (65, 75, 115)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 2, btn_w, btn_h, "Temas", self.font_medium, (90, 65, 125)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 3, btn_w, btn_h, "Salir", self.font_medium, (125, 45, 45)),
        ]

    def _build_mode_select(self):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        card_h = int(470 * scale)
        card_top = cy - card_h // 2 - int(10 * scale)
        btn_w = int(295 * scale)
        btn_h = int(44 * scale)
        btn_spacing = int(49 * scale)
        start_y = card_top + int(88 * scale)
        self.buttons["mode_select"] = [
            Button(cx - btn_w // 2, start_y, btn_w, btn_h, "Clásico", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, start_y + btn_spacing, btn_w, btn_h, "Contrarreloj (120s)", self.font_medium, (160, 105, 35)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 2, btn_w, btn_h, "Desafíos y Puzles", self.font_medium, (65, 80, 140)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 3, btn_w, btn_h, "Zen", self.font_medium, (60, 115, 155)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 4, btn_w, btn_h, "Multijugador", self.font_medium, (135, 65, 135)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 5 + int(6 * scale), btn_w, int(40 * scale), "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_challenge_select(self):
        cx = self._cx()
        scale = self.ui_scale
        btn_w = int(280 * scale)
        self.buttons["challenge_select"] = [
            Button(cx - btn_w // 2, self.height - int(60 * scale), btn_w, int(44 * scale), "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_changelog(self):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        card_h = int(460 * scale)
        card_top = cy - card_h // 2 - int(10 * scale)
        btn_y = card_top + card_h - int(52 * scale)
        btn_w = int(140 * scale)
        btn_h = int(38 * scale)
        self.buttons["changelog"] = [
            Button(cx - int(195 * scale), btn_y, btn_w, btn_h, "Anterior", self.font_small, (45, 55, 75)),
            Button(cx + int(55 * scale), btn_y, btn_w, btn_h, "Siguiente", self.font_small, (45, 55, 75)),
            Button(cx - int(70 * scale), btn_y, int(140 * scale), btn_h, "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_multi_menu(self):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        card_h = int(410 * scale)
        card_top = cy - card_h // 2 - int(10 * scale)
        btn_w = int(295 * scale)
        btn_h = int(48 * scale)
        btn_spacing = int(58 * scale)
        start_y = card_top + int(105 * scale)
        self.buttons["multi_menu"] = [
            Button(cx - btn_w // 2, start_y, btn_w, btn_h, "Crear Sala (Host)", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, start_y + btn_spacing, btn_w, btn_h, "Unirse a Sala", self.font_medium, (60, 115, 155)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 2, btn_w, btn_h, "Pass & Play (Local)", self.font_medium, (135, 65, 135)),
            Button(cx - btn_w // 2, start_y + btn_spacing * 3 + int(6 * scale), btn_w, int(42 * scale), "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_multi_host(self):
        cx = self._cx()
        scale = self.ui_scale
        btn_w = int(320 * scale)
        self.fair_play_btn = Button(cx - btn_w // 2, min(self.height - int(175 * scale), int(355 * scale)), btn_w, int(38 * scale), "Partida Justa: ACTIVADA", self.font_small, (35, 80, 70))
        self.buttons["multi_host"] = [
            self.fair_play_btn,
            Button(cx - btn_w // 2, min(self.height - int(130 * scale), int(405 * scale)), btn_w, int(48 * scale), "INICIAR PARTIDA", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, min(self.height - int(72 * scale), int(465 * scale)), btn_w, int(42 * scale), "Cancelar", self.font_medium, (125, 45, 45)),
        ]

    def _build_multi_join(self):
        cx = self._cx()
        scale = self.ui_scale
        btn_w = int(310 * scale)
        start_y = min(self.height - int(120 * scale), max(int(360 * scale), self._cy() + int(115 * scale)))
        self.buttons["multi_join"] = [
            Button(cx - btn_w // 2, start_y, btn_w, int(46 * scale), "Conectar a IP", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, start_y + int(52 * scale), btn_w, int(42 * scale), "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_pause(self):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        modal_h = int(280 * scale)
        modal_top = cy - modal_h // 2
        btn_w = int(270 * scale)
        btn_h = int(48 * scale)
        start_y = modal_top + int(135 * scale)
        self.buttons["pause"] = [
            Button(cx - btn_w // 2, start_y, btn_w, btn_h, "Continuar", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, start_y + int(60 * scale), btn_w, btn_h, "Menú Principal", self.font_medium, (85, 85, 100)),
        ]

    def _build_game_over(self):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        modal_h = int(420 * scale)
        modal_top = max(int(25 * scale), cy - modal_h // 2)
        btn_w = int(270 * scale)
        btn_h = int(46 * scale)
        start_y = modal_top + int(295 * scale)
        self.buttons["game_over"] = [
            Button(cx - btn_w // 2, start_y, btn_w, btn_h, "Jugar de Nuevo", self.font_medium, (50, 125, 75)),
            Button(cx - btn_w // 2, start_y + int(56 * scale), btn_w, btn_h, "Menú Principal", self.font_medium, (85, 85, 100)),
        ]

    def _build_achievements(self):
        cx = self._cx()
        scale = self.ui_scale
        btn_w = int(280 * scale)
        self.buttons["achievements"] = [
            Button(cx - btn_w // 2, self.height - int(60 * scale), btn_w, int(44 * scale), "Volver", self.font_medium, (85, 85, 100)),
        ]

    def _build_theme_select(self):
        cx = self._cx()
        scale = self.ui_scale
        btn_w = int(280 * scale)
        self.buttons["theme_select"] = [
            Button(cx - btn_w // 2, self.height - int(60 * scale), btn_w, int(44 * scale), "Volver", self.font_medium, (85, 85, 100)),
        ]

    def update(self, dt):
        if self.state not in ("playing", "pause", "game_over"):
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
                if getattr(self, "changelog_btn_rect", None) and self.changelog_btn_rect.collidepoint(mx, my):
                    self.state = "changelog"
                    self.changelog_version_idx = 0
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
            elif self.state == "multi_host":
                if hasattr(self, "fair_play_btn") and self.fair_play_btn.clicked(mx, my):
                    return "toggle_fair_play"
            elif self.state == "multi_join":
                for ip, rect in self.lan_room_rects.items():
                    if rect.collidepoint(mx, my):
                        self.input_ip = ip
                        return "join_game"
            elif self.state == "challenge_select":
                for lvl_id, rect in getattr(self, "challenge_card_rects", {}).items():
                    if rect.collidepoint(mx, my):
                        self.selected_mode = "challenge"
                        self.selected_challenge_id = lvl_id
                        return "start_challenge"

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
        if self.state == "multi_join" and self.is_connected:
            if len(btns) > 1 and btns[1].clicked(mx, my):
                return self._on_button(self.state, btns[1].text)
            return None
        for btn in btns:
            if btn.clicked(mx, my):
                return self._on_button(self.state, btn.text)
        return None

    def _on_button(self, state, text):
        norm = text.strip().lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
        if state == "menu":
            if norm == "jugar":
                self.state = "mode_select"
            elif "logro" in norm:
                self.state = "achievements"
            elif norm == "temas":
                self.state = "theme_select"
            elif norm == "salir":
                return "quit"
        elif state == "mode_select":
            if norm == "volver":
                self.state = "menu"
            elif "desafio" in norm or "puzle" in norm:
                self.state = "challenge_select"
            elif norm == "multijugador":
                self.state = "multi_menu"
            elif "clasico" in norm:
                self.selected_mode = "classic"
                self.state = "playing"
                return "start_game"
            elif "contrarrel" in norm or "timed" in norm:
                self.selected_mode = "timed"
                self.state = "playing"
                return "start_game"
            elif "zen" in norm:
                self.selected_mode = "zen"
                self.state = "playing"
                return "start_game"
        elif state == "challenge_select":
            if "volver" in norm:
                self.state = "mode_select"
        elif state == "changelog":
            from src.systems.changelog import CHANGELOG
            if "anterior" in norm:
                self.changelog_version_idx = min(len(CHANGELOG) - 1, self.changelog_version_idx + 1)
            elif "siguiente" in norm:
                self.changelog_version_idx = max(0, self.changelog_version_idx - 1)
            elif "volver" in norm:
                self.state = "menu"
        elif state == "multi_menu":
            if "host" in norm or "crear" in norm:
                self.state = "multi_host"
                self.network_status_text = ""
                return "host_game"
            elif "unirse" in norm:
                self.state = "multi_join"
                self.network_status_text = ""
                return "start_discovery"
            elif "pass" in norm or "local" in norm:
                self.selected_mode = "multiplayer"
                self.state = "playing"
                return "start_game"
            elif norm == "volver":
                self.state = "mode_select"
        elif state == "multi_host":
            if "iniciar" in norm:
                return "start_multi_game"
            elif "cancelar" in norm or "volver" in norm:
                self.state = "multi_menu"
                return "cancel_network"
        elif state == "multi_join":
            if "conectar" in norm:
                return "join_game"
            elif "volver" in norm or "cancelar" in norm or "salir" in norm:
                self.state = "multi_menu"
                return "cancel_network"
        elif state == "pause":
            if "continuar" in norm:
                self.state = "playing"
                return "resumed"
            elif "menu" in norm:
                self.state = "menu"
        elif state == "game_over":
            if "sala" in norm or "jugar" in norm or "nuevo" in norm or "reiniciar" in norm:
                if self.selected_mode == "online_versus":
                    return "return_to_lobby"
                elif self.selected_mode == "challenge":
                    self.state = "playing"
                    return "start_challenge"
                else:
                    self.state = "playing"
                    return "restart"
            elif "menu" in norm or "salir" in norm:
                if self.selected_mode == "online_versus":
                    self.state = "menu"
                    return "cancel_network"
                self.state = "menu"
        elif state in ("achievements", "theme_select"):
            if "volver" in norm:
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

        if self.state == "menu":
            if getattr(self, "changelog_btn_rect", None) and self.changelog_btn_rect.collidepoint(mx, my):
                any_hover = True
            if self.update_badge_rect and self.update_badge_rect.collidepoint(mx, my):
                any_hover = True

        try:
            cursor = pygame.SYSTEM_CURSOR_HAND if any_hover else pygame.SYSTEM_CURSOR_ARROW
            pygame.mouse.set_cursor(cursor)
        except Exception:
            pass

    def draw(self, surface, game_data=None):
        t = get_theme(self.selected_theme)
        
        if self.state not in ("playing", "pause", "game_over"):
            self.auto_game.draw(surface, self.width, self.height)
        else:
            surface.fill(t["bg"])

        mx, my = pygame.mouse.get_pos()
        self.update_buttons(mx, my)

        if self.state == "menu":
            self._draw_menu(surface, t)
        elif self.state == "mode_select":
            self._draw_mode_select(surface, t)
        elif self.state == "challenge_select":
            self._draw_challenge_select(surface, t)
        elif self.state == "changelog":
            self._draw_changelog(surface, t)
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
        scale = self.ui_scale
        card_w = int(380 * scale)
        card_h = int(410 * scale)
        card_rect = pygame.Rect(cx - card_w // 2, cy - card_h // 2 - int(10 * scale), card_w, card_h)

        # Frosted glass card backplate
        glass = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        glass.fill((18, 20, 32, 235))
        surface.blit(glass, card_rect.topleft)
        pygame.draw.rect(surface, (60, 68, 95), card_rect, 1, border_radius=16)

        title_y = card_rect.y + int(24 * scale)
        draw_text(surface, "BLOCK BLAST", self.font_title, t["highlight"], cx, title_y, shadow=True)
        draw_text(surface, "Selecciona una opción para comenzar", self.font_small, (215, 220, 235), cx, title_y + int(46 * scale))

        for btn in self.buttons["menu"]:
            btn.draw(surface)

        # Version badge / Changelog button at bottom right
        ver_str = f"v{GAME_VERSION} - Novedades"
        ver_surf = self.font_small.render(ver_str, True, (210, 220, 240))
        vw, vh = ver_surf.get_size()
        badge_w, badge_h = vw + int(18 * scale), vh + int(10 * scale)
        bx = self.width - badge_w - int(15 * scale)
        by = self.height - badge_h - int(15 * scale)
        self.changelog_btn_rect = pygame.Rect(bx, by, badge_w, badge_h)

        mx, my = pygame.mouse.get_pos()
        is_hov = self.changelog_btn_rect.collidepoint(mx, my)
        bg_col = (35, 45, 65) if is_hov else (20, 24, 35)
        border_col = (100, 180, 255) if is_hov else (55, 65, 85)
        pygame.draw.rect(surface, bg_col, self.changelog_btn_rect, border_radius=6)
        pygame.draw.rect(surface, border_col, self.changelog_btn_rect, 1, border_radius=6)
        surface.blit(ver_surf, (bx + int(9 * scale), by + int(5 * scale)))

        # Update notification banner if available
        if self.updater.update_available:
            badge_w, badge_h = int(380 * scale), int(38 * scale)
            badge_y = int(12 * scale)
            self.update_badge_rect = pygame.Rect(cx - badge_w // 2, badge_y, badge_w, badge_h)

            if self.updater.is_downloading:
                pygame.draw.rect(surface, (25, 30, 45), self.update_badge_rect, border_radius=8)
                pygame.draw.rect(surface, (70, 140, 200), self.update_badge_rect, 1, border_radius=8)
                fill_w = int((badge_w - 4) * self.updater.download_progress)
                if fill_w > 0:
                    pygame.draw.rect(surface, (40, 130, 75), (self.update_badge_rect.x + 2, self.update_badge_rect.y + 2, fill_w, badge_h - 4), border_radius=6)
                pct = int(self.updater.download_progress * 100)
                draw_text(surface, f"Descargando v{self.updater.latest_version}... {pct}%", self.font_small, (255, 255, 255), cx, badge_y + int(8 * scale))
            else:
                pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.006))
                pygame.draw.rect(surface, (25, 75, 45), self.update_badge_rect, border_radius=8)
                pygame.draw.rect(surface, (80, pulse, 120), self.update_badge_rect, 2, border_radius=8)
                draw_text(surface, f"¡Nueva versión v{self.updater.latest_version}! Clic para actualizar", self.font_small, (255, 255, 255), cx, badge_y + int(8 * scale))
        elif self.updater.status_message:
            draw_text(surface, self.updater.status_message, self.font_small, (150, 160, 180), cx, 20)

    def _draw_mode_select(self, surface, t):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        card_w = int(380 * scale)
        card_h = int(470 * scale)
        card_rect = pygame.Rect(cx - card_w // 2, cy - card_h // 2 - int(10 * scale), card_w, card_h)

        glass = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        glass.fill((18, 20, 32, 235))
        surface.blit(glass, card_rect.topleft)
        pygame.draw.rect(surface, (60, 68, 95), card_rect, 1, border_radius=16)

        title_y = card_rect.y + int(20 * scale)
        draw_text(surface, "Modos de Juego", self.font_title, t["highlight"], cx, title_y, shadow=True)
        draw_text(surface, "Selecciona una modalidad", self.font_small, (215, 220, 235), cx, title_y + int(42 * scale))
        for btn in self.buttons["mode_select"]:
            btn.draw(surface)

    def _draw_challenge_select(self, surface, t):
        scale = self.ui_scale
        cx = self._cx()
        draw_text(surface, "Desafíos y Puzles", self.font_title, t["highlight"], cx, int(22 * scale), shadow=True)
        draw_text(surface, "Supera cada nivel con objetivos únicos", self.font_small, (190, 195, 210), cx, int(62 * scale))

        from src.core.challenges import CHALLENGES
        completed = self.storage.get_completed_challenges()
        self.challenge_card_rects = {}

        y = int(95 * scale)
        card_w = int(430 * scale)
        card_h = int(64 * scale)
        spacing = int(72 * scale)

        for lvl_id, cdata in CHALLENGES.items():
            if y + card_h > self.height - int(65 * scale):
                break
            card_rect = pygame.Rect(cx - card_w // 2, y, card_w, card_h)
            self.challenge_card_rects[lvl_id] = card_rect

            is_done = lvl_id in completed
            card_bg = (28, 40, 32) if is_done else (22, 25, 36)
            border_c = (80, 200, 120) if is_done else (55, 65, 85)

            pygame.draw.rect(surface, card_bg, card_rect, border_radius=10)
            pygame.draw.rect(surface, border_c, card_rect, 1, border_radius=10)

            name_col = (255, 255, 255) if is_done else (220, 225, 240)
            n_surf = self.font_medium.render(cdata["name"], True, name_col)
            surface.blit(n_surf, (cx - card_w // 2 + int(14 * scale), y + int(8 * scale)))

            desc_surf = self.font_small.render(cdata["description"], True, (150, 160, 185))
            surface.blit(desc_surf, (cx - card_w // 2 + int(14 * scale), y + int(34 * scale)))

            badge_txt = "SUPERADO" if is_done else "JUGAR"
            badge_col = (80, 220, 120) if is_done else (100, 200, 255)
            badge_surf = self.font_small.render(badge_txt, True, badge_col)
            surface.blit(badge_surf, (cx + card_w // 2 - badge_surf.get_width() - int(14 * scale), y + int(20 * scale)))

            y += spacing

        for btn in self.buttons["challenge_select"]:
            btn.draw(surface)

    def _draw_changelog(self, surface, t):
        scale = self.ui_scale
        cx = self._cx()
        cy = self._cy()

        from src.systems.changelog import CHANGELOG
        v_idx = max(0, min(self.changelog_version_idx, len(CHANGELOG) - 1))
        vdata = CHANGELOG[v_idx]

        card_w = int(500 * scale)
        card_h = int(460 * scale)
        card_rect = pygame.Rect(cx - card_w // 2, cy - card_h // 2 - int(10 * scale), card_w, card_h)

        glass = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        glass.fill((18, 20, 32, 235))
        surface.blit(glass, card_rect.topleft)
        pygame.draw.rect(surface, (65, 75, 105), card_rect, 1, border_radius=16)

        title_y = card_rect.y + int(18 * scale)
        draw_text(surface, "Registro de Cambios", self.font_title, t["highlight"], cx, title_y, shadow=True)

        v_header = f"Versión v{vdata['version']}  •  {vdata['date']}"
        draw_text(surface, v_header, self.font_small, (160, 210, 255), cx, title_y + int(42 * scale))

        t_surf = self.font_medium.render(f"« {vdata['title']} »", True, (255, 255, 255))
        surface.blit(t_surf, (cx - t_surf.get_width() // 2, title_y + int(66 * scale)))

        # Changes list
        list_y = title_y + int(98 * scale)
        spacing = int(27 * scale)
        for tag, desc, tag_col in vdata["changes"]:
            if list_y > card_rect.bottom - int(65 * scale):
                break
            
            # Tag badge
            tag_surf = self.font_small.render(tag, True, tag_col)
            surface.blit(tag_surf, (card_rect.x + int(20 * scale), list_y))

            # Description
            desc_surf = self.font_small.render(desc, True, (220, 225, 240))
            surface.blit(desc_surf, (card_rect.x + int(105 * scale), list_y))

            list_y += spacing

        # Page indicator
        page_txt = f"{v_idx + 1} / {len(CHANGELOG)}"
        draw_text(surface, page_txt, self.font_small, (140, 145, 160), cx, card_rect.bottom - int(66 * scale))

        for btn in self.buttons["changelog"]:
            btn.draw(surface)

    def _draw_multi_menu(self, surface, t):
        cx = self._cx()
        cy = self._cy()
        scale = self.ui_scale
        card_w = int(380 * scale)
        card_h = int(410 * scale)
        card_rect = pygame.Rect(cx - card_w // 2, cy - card_h // 2 - int(10 * scale), card_w, card_h)

        glass = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        glass.fill((18, 20, 32, 235))
        surface.blit(glass, card_rect.topleft)
        pygame.draw.rect(surface, (60, 68, 95), card_rect, 1, border_radius=16)

        title_y = card_rect.y + int(22 * scale)
        draw_text(surface, "Multijugador", self.font_title, t["highlight"], cx, title_y, shadow=True)
        draw_text(surface, "Juega en tiempo real por LAN u Online", self.font_small, (210, 215, 230), cx, title_y + int(44 * scale))
        for btn in self.buttons["multi_menu"]:
            btn.draw(surface)

    def _draw_multi_host(self, surface, t, game_data=None):
        cx = self._cx()
        draw_text(surface, "Sala Multijugador (Host)", self.font_large, t["highlight"], cx, 25, shadow=True)

        draw_text(surface, "TU DIRECCIÓN IP PARA COMPARTIR", self.font_small, (180, 190, 215), cx, 65)
        ip_box = pygame.Rect(cx - 160, 85, 320, 40)
        pygame.draw.rect(surface, (25, 30, 45), ip_box, border_radius=10)
        pygame.draw.rect(surface, t["highlight"], ip_box, 1, border_radius=10)
        ip_txt = self.font_medium.render(self.host_ip, True, (255, 255, 255))
        surface.blit(ip_txt, (cx - ip_txt.get_width() // 2, ip_box.centery - ip_txt.get_height() // 2))

        # Connected Players Card
        players = (game_data or {}).get("connected_players", [("p1", "Jugador 1 (Tú)")])
        fair_play = (game_data or {}).get("fair_play", True)
        p_card = pygame.Rect(cx - 180, 135, 360, 200)
        pygame.draw.rect(surface, (20, 22, 32), p_card, border_radius=12)
        pygame.draw.rect(surface, (55, 60, 80), p_card, 1, border_radius=12)

        draw_text(surface, f"JUGADORES CONECTADOS ({len(players)}/4)", self.font_small, t["highlight"], cx, 148)

        for i, (pid, pname) in enumerate(players[:4]):
            py = 172 + i * 36
            slot_rect = pygame.Rect(cx - 160, py, 320, 30)
            is_me = (pid == "p1")
            pygame.draw.rect(surface, (30, 45, 60) if is_me else (28, 32, 45), slot_rect, border_radius=6)
            pygame.draw.rect(surface, (70, 140, 200) if is_me else (50, 55, 75), slot_rect, 1, border_radius=6)

            tag = " (Anfitrión - Tú)" if is_me else " (Conectado)"
            p_surf = self.font_small.render(f"{pname}{tag}", True, (255, 255, 255) if is_me else (210, 215, 230))
            surface.blit(p_surf, (cx - p_surf.get_width() // 2, slot_rect.centery - p_surf.get_height() // 2))

        self.fair_play_btn.text = f"Partida Justa (Piezas Idénticas): {'ON' if fair_play else 'OFF'}"
        self.fair_play_btn.bg_color = (35, 80, 70) if fair_play else (75, 45, 45)

        start_btn = self.buttons["multi_host"][1]
        if len(players) >= 2:
            start_btn.bg_color = (40, 140, 70)
            start_btn.text = f"INICIAR ({len(players)} JUGADORES)"
        else:
            start_btn.bg_color = (55, 60, 75)
            start_btn.text = "Esperando rivales..."
            pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.006))
            draw_text(surface, "Esperando al menos 1 jugador más...", self.font_small, (100, pulse, 255), cx, 320)

        for btn in self.buttons["multi_host"]:
            btn.draw(surface)

    def _draw_multi_join(self, surface, t, game_data=None):
        cx = self._cx()
        draw_text(surface, "Unirse a Sala", self.font_large, t["highlight"], cx, 25, shadow=True)

        is_connected = (game_data or {}).get("is_connected", False)
        players = (game_data or {}).get("connected_players", [])
        lan_rooms = (game_data or {}).get("lan_rooms", [])

        if is_connected:
            self.is_connected = True
            card_rect = pygame.Rect(cx - 180, 100, 360, 240)
            pygame.draw.rect(surface, (20, 24, 35), card_rect, border_radius=12)
            pygame.draw.rect(surface, (50, 200, 120), card_rect, 2, border_radius=12)

            draw_text(surface, "¡CONECTADO A LA SALA!", self.font_medium, (50, 255, 120), cx, 125)
            draw_text(surface, f"Jugadores en la sala: {len(players)}/4", self.font_small, (220, 220, 240), cx, 160)

            for i, (pid, pname) in enumerate(players[:4]):
                py = 190 + i * 26
                p_tag = " (Anfitrión)" if pid == "p1" else ""
                draw_text(surface, f"{pname}{p_tag}", self.font_small, (200, 210, 230), cx, py)

            pulse = int(180 + 75 * math.sin(pygame.time.get_ticks() * 0.006))
            draw_text(surface, "Esperando que el anfitrión inicie...", self.font_medium, (255, pulse, 80), cx, 305)

            if len(self.buttons["multi_join"]) > 1:
                disconnect_btn = self.buttons["multi_join"][1]
                disconnect_btn.text = "Salir de la Sala"
                disconnect_btn.draw(surface)
        else:
            self.is_connected = False
            if len(self.buttons["multi_join"]) > 1:
                self.buttons["multi_join"][1].text = "Volver"

            # LAN Discovered Rooms
            self.lan_room_rects.clear()
            draw_text(surface, "SALAS ENCONTRADAS EN TU RED (LAN)", self.font_small, (120, 220, 255), cx, 65)

            if lan_rooms:
                for idx, room in enumerate(lan_rooms[:3]):
                    ry = 85 + idx * 52
                    r_rect = pygame.Rect(cx - 160, ry, 320, 46)
                    self.lan_room_rects[room["ip"]] = r_rect
                    pygame.draw.rect(surface, (25, 45, 65), r_rect, border_radius=8)
                    pygame.draw.rect(surface, (0, 220, 255), r_rect, 1, border_radius=8)

                    r_title = self.font_small.render(f"{room['name']} ({room['players']}/4)", True, (255, 255, 255))
                    surface.blit(r_title, (cx - 145, ry + 5))
                    fair_tag = "Justa" if room.get("fair_play", True) else "Azar"
                    r_sub = self.font_small.render(f"IP: {room['ip']}  •  {fair_tag}", True, (150, 210, 235))
                    surface.blit(r_sub, (cx - 145, ry + 24))

                    join_badge = self.font_small.render("ENTRAR", True, (0, 255, 180))
                    surface.blit(join_badge, (cx + 80, ry + 13))
            else:
                pulse = int(160 + 80 * math.sin(pygame.time.get_ticks() * 0.006))
                no_rooms_rect = pygame.Rect(cx - 160, 85, 320, 46)
                pygame.draw.rect(surface, (20, 24, 35), no_rooms_rect, border_radius=8)
                draw_text(surface, "Buscando salas en tu red local...", self.font_small, (100, pulse, 255), cx, 98)

            # Manual IP Box
            draw_text(surface, "O INGRESA UNA IP DIRECTA (INTERNET / HAMACHI)", self.font_small, (160, 170, 195), cx, 215)
            input_box = pygame.Rect(cx - 160, 235, 320, 44)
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
                draw_text(surface, self.network_status_text, self.font_small, (255, 100, 100), cx, 295)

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
        scale = self.ui_scale
        modal_w = int(360 * scale)
        modal_h = int(270 * scale)
        modal_rect = pygame.Rect(cx - modal_w // 2, cy - modal_h // 2, modal_w, modal_h)
        pygame.draw.rect(surface, (25, 25, 35), modal_rect, border_radius=14)
        pygame.draw.rect(surface, t["highlight"], modal_rect, 2, border_radius=14)

        draw_text(surface, "PAUSA", self.font_title, t["highlight"], cx, cy - int(95 * scale), shadow=True)
        draw_text(surface, "Partida en pausa", self.font_small, (180, 180, 190), cx, cy - int(50 * scale))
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
        scale = self.ui_scale
        mode = (game_data or {}).get("mode", "classic")

        if mode == "online_versus":
            modal_w = int(430 * scale)
            modal_h = int(500 * scale)
            modal_rect = pygame.Rect(cx - modal_w // 2, max(int(25 * scale), cy - modal_h // 2), modal_w, modal_h)
            pygame.draw.rect(surface, (22, 24, 36), modal_rect, border_radius=16)
            pygame.draw.rect(surface, t["highlight"], modal_rect, 2, border_radius=16)

            draw_text(surface, "RESULTADOS VERSUS", self.font_large, t["highlight"], cx, modal_rect.y + int(20 * scale), shadow=True)

            all_scores = (game_data or {}).get("leaderboard", [])
            medals = ["1º", "2º", "3º", "4º", "5º"]
            rank_colors = [(255, 215, 0), (200, 210, 225), (205, 127, 50), (180, 180, 190), (180, 180, 190)]

            for idx, (pname, pscore, is_me) in enumerate(all_scores[:4]):
                ry = modal_rect.y + int(68 * scale) + idx * int(60 * scale)
                row_w = int(380 * scale)
                row_h = int(52 * scale)
                row_rect = pygame.Rect(cx - row_w // 2, ry, row_w, row_h)
                row_bg = (40, 55, 75) if is_me else (28, 30, 42)
                border_c = t["highlight"] if is_me else (55, 60, 75)

                pygame.draw.rect(surface, row_bg, row_rect, border_radius=10)
                pygame.draw.rect(surface, border_c, row_rect, 2 if is_me else 1, border_radius=10)

                medal = medals[idx] if idx < len(medals) else f"{idx+1}º"
                m_col = rank_colors[idx] if idx < len(rank_colors) else (200, 200, 200)

                # Medal on left
                draw_text(surface, medal, self.font_medium, m_col, row_rect.x + int(26 * scale), ry + int(14 * scale))
                
                # Name left-aligned with safe space
                me_tag = " (Tú)" if is_me else ""
                name_surf = self.font_medium.render(f"{pname}{me_tag}", True, (255, 255, 255) if is_me else (210, 215, 230))
                surface.blit(name_surf, (row_rect.x + int(56 * scale), ry + (row_h - name_surf.get_height()) // 2))

                # Score right-aligned cleanly
                score_surf = self.font_large.render(f"{pscore} pts", True, t["highlight"] if idx == 0 else (240, 240, 250))
                surface.blit(score_surf, (row_rect.right - int(16 * scale) - score_surf.get_width(), ry + (row_h - score_surf.get_height()) // 2))

            if len(self.buttons["game_over"]) >= 2:
                self.buttons["game_over"][0].text = "Volver a la Sala"
                self.buttons["game_over"][1].text = "Salir de la Sala"
            for btn in self.buttons["game_over"]:
                btn.draw(surface)
        else:
            modal_w = int(390 * scale)
            modal_h = int(420 * scale)
            modal_rect = pygame.Rect(cx - modal_w // 2, max(int(25 * scale), cy - modal_h // 2), modal_w, modal_h)
            pygame.draw.rect(surface, (25, 25, 35), modal_rect, border_radius=16)
            pygame.draw.rect(surface, (60, 60, 80), modal_rect, 2, border_radius=16)

            draw_text(surface, "FIN DEL JUEGO", self.font_title, (255, 80, 80), cx, modal_rect.y + int(20 * scale), shadow=True)

            if game_data:
                if mode == "multiplayer":
                    p1 = game_data.get("player1_score", 0)
                    p2 = game_data.get("player2_score", 0)
                    winner = "¡Jugador 1 gana!" if p1 > p2 else "¡Jugador 2 gana!" if p2 > p1 else "¡Empate!"
                    draw_text(surface, winner, self.font_medium, t["highlight"], cx, modal_rect.y + int(75 * scale))
                    draw_text(surface, f"P1: {p1}   vs   P2: {p2}", self.font_medium, (220, 220, 220), cx, modal_rect.y + int(120 * scale))
                elif mode == "challenge":
                    is_comp = game_data.get("is_completed", False)
                    c_name = game_data.get("challenge_name", "Desafío")
                    status_txt = "¡DESAFÍO COMPLETADO!" if is_comp else "DESAFÍO FALLIDO"
                    status_col = (80, 220, 120) if is_comp else (255, 90, 90)
                    draw_text(surface, status_txt, self.font_large, status_col, cx, modal_rect.y + int(70 * scale))
                    draw_text(surface, c_name, self.font_small, (200, 210, 230), cx, modal_rect.y + int(112 * scale))
                    score = game_data.get("score", 0)
                    lines = game_data.get("lines_cleared", 0)
                    draw_text(surface, f"Puntaje: {score} pts  •  Líneas: {lines}", self.font_medium, t["highlight"], cx, modal_rect.y + int(155 * scale))
                else:
                    score = game_data.get("score", 0)
                    hs = self.storage.get_highscore(mode)
                    is_new_hs = game_data.get("is_new_highscore", False) or (score > 0 and score >= hs)

                    if is_new_hs:
                        badge_w = int(220 * scale)
                        badge_h = int(32 * scale)
                        badge_rect = pygame.Rect(cx - badge_w // 2, modal_rect.y + int(72 * scale), badge_w, badge_h)
                        pygame.draw.rect(surface, (200, 140, 20), badge_rect, border_radius=8)
                        draw_text(surface, "¡NUEVO RÉCORD!", self.font_small, (255, 255, 255), cx, modal_rect.y + int(78 * scale))
                        draw_text(surface, f"Puntaje: {score}", self.font_large, (255, 220, 50), cx, modal_rect.y + int(125 * scale))
                        draw_text(surface, f"Mejor Marca: {hs}", self.font_small, (180, 180, 180), cx, modal_rect.y + int(175 * scale))
                    else:
                        draw_text(surface, "Puntaje", self.font_small, (180, 180, 180), cx, modal_rect.y + int(80 * scale))
                        draw_text(surface, f"{score}", self.font_large, t["highlight"], cx, modal_rect.y + int(110 * scale))
                        draw_text(surface, f"Récord Actual: {hs}", self.font_small, (180, 180, 180), cx, modal_rect.y + int(168 * scale))

            if len(self.buttons["game_over"]) >= 2:
                self.buttons["game_over"][0].text = "Jugar de Nuevo"
                self.buttons["game_over"][1].text = "Menú Principal"
            for btn in self.buttons["game_over"]:
                btn.draw(surface)

    def _draw_achievements(self, surface, t):
        scale = self.ui_scale
        draw_text(surface, "Logros y Estadísticas", self.font_title, t["highlight"], self._cx(), int(18 * scale), shadow=True)
        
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
                ("first_line", "Primera Línea", "Elimina tu primera fila o columna"),
                ("combo5", "Combo x5", "Encadena 5 jugadas seguidas con líneas"),
                ("score1000", "1000 Puntos", "Alcanza 1000 puntos en una partida"),
                ("games10", "10 Partidas", "Juega un total de 10 partidas"),
                ("zen100", "Zen Master", "Alcanza 100 puntos en Modo Zen"),
                ("timed200", "Reloj Veloz", "Alcanza 200 puntos en Contrarreloj"),
                ("multi_win", "Campeón Multijugador", "Gana una partida multijugador"),
            ]
            y = int(105 * scale)
            card_w = int(420 * scale)
            card_h = int(48 * scale)
            spacing = int(52 * scale)
            for key, name, desc in achievements:
                if y + card_h > self.height - int(65 * scale):
                    break
                unlocked = self.storage.get_achievement(key)
                card_rect = pygame.Rect(cx - card_w // 2, y, card_w, card_h)
                card_bg = (35, 45, 40) if unlocked else (25, 25, 35)
                border_c = t["highlight"] if unlocked else (55, 55, 70)
                pygame.draw.rect(surface, card_bg, card_rect, border_radius=8)
                pygame.draw.rect(surface, border_c, card_rect, 1 if not unlocked else 2, border_radius=8)

                badge = "[ Desbloqueado ]" if unlocked else "[ Bloqueado ]"
                name_color = (255, 255, 255) if unlocked else (160, 160, 170)

                name_txt = self.font_small.render(f"{name}  {badge}", True, name_color)
                surface.blit(name_txt, (cx - card_w // 2 + int(14 * scale), y + int(5 * scale)))
                desc_txt = self.font_small.render(desc, True, (140, 145, 160))
                surface.blit(desc_txt, (cx - card_w // 2 + int(14 * scale), y + int(24 * scale)))
                y += spacing
        else:
            stats = self.storage.get_stats()
            sec = stats.get("total_playtime_seconds", 0)
            hours = int(sec // 3600)
            mins = int((sec % 3600) // 60)
            secs = int(sec % 60)
            time_str = f"{hours}h {mins}m" if hours > 0 else f"{mins}m {secs}s"

            cards = [
                ("Partidas Jugadas", str(self.storage.get_games_played()), "Total acumulado", t["highlight"]),
                ("Piezas Colocadas", f"{stats.get('total_pieces_placed', 0):,}", "Piezas en tablero", (100, 200, 255)),
                ("Líneas Despejadas", f"{stats.get('total_lines_cleared', 0):,}", "Filas y columnas", (255, 200, 50)),
                ("Mayor Combo", f"x{stats.get('max_combo', 0)}", "Récord en racha", (255, 120, 50)),
                ("Tiempo Jugado", time_str, "Tiempo en partida", (120, 255, 150)),
                ("Puntos Totales", f"{stats.get('total_score', 0):,}", "Suma histórica", (255, 220, 100)),
            ]

            card_w, card_h = int(200 * scale), int(108 * scale)
            spacing_x = int(216 * scale)
            spacing_y = int(118 * scale)
            for idx, (title, val_str, subtitle, val_color) in enumerate(cards):
                col = idx % 2
                row = idx // 2
                x = cx - int(210 * scale) + col * spacing_x
                y = int(110 * scale) + row * spacing_y

                card_rect = pygame.Rect(x, y, card_w, card_h)
                pygame.draw.rect(surface, (25, 27, 38), card_rect, border_radius=12)
                pygame.draw.rect(surface, (55, 60, 80), card_rect, 1, border_radius=12)

                t_surf = self.font_small.render(title, True, (210, 215, 230))
                surface.blit(t_surf, (x + int(12 * scale), y + int(10 * scale)))

                v_surf = self.font_large.render(val_str, True, val_color)
                surface.blit(v_surf, (x + int(12 * scale), y + int(34 * scale)))

                s_surf = self.font_small.render(subtitle, True, (140, 145, 160))
                surface.blit(s_surf, (x + int(12 * scale), y + int(78 * scale)))

        for btn in self.buttons["achievements"]:
            btn.draw(surface)

    def _draw_theme_select(self, surface, t):
        scale = self.ui_scale
        cx = self._cx()
        draw_text(surface, "Seleccionar Tema", self.font_title, t["highlight"], cx, int(22 * scale), shadow=True)
        draw_text(surface, "Haz clic en una tarjeta para activar el tema", self.font_small, (190, 195, 210), cx, int(58 * scale))

        card_w = int(265 * scale)
        card_h = int(66 * scale)
        gap_x = int(18 * scale)
        gap_y = int(10 * scale)
        total_w = card_w * 2 + gap_x
        start_x = cx - total_w // 2
        start_y = int(88 * scale)

        self.theme_card_rects = {}
        for idx, (key, theme) in enumerate(THEMES.items()):
            col = idx % 2
            row = idx // 2
            card_x = start_x + col * (card_w + gap_x)
            card_y = start_y + row * (card_h + gap_y)

            # If last lone card, center it
            if idx == len(THEMES) - 1 and len(THEMES) % 2 == 1:
                card_x = cx - card_w // 2

            card_rect = pygame.Rect(card_x, card_y, card_w, card_h)
            self.theme_card_rects[key] = card_rect
            is_active = (key == self.selected_theme)

            card_bg = (32, 38, 52) if is_active else (20, 22, 32)
            border_c = t["highlight"] if is_active else (55, 60, 75)
            border_w = 2 if is_active else 1

            pygame.draw.rect(surface, card_bg, card_rect, border_radius=10)
            pygame.draw.rect(surface, border_c, card_rect, border_w, border_radius=10)

            title_color = t["highlight"] if is_active else (240, 240, 245)
            status = "ACTIVO" if is_active else ""
            name_surf = self.font_medium.render(f"{theme['name']} {status}", True, title_color)
            surface.blit(name_surf, (card_x + int(12 * scale), card_y + int(6 * scale)))

            # Swatches of piece colors
            pieces_list = list(theme["pieces"].values())[:6]
            swatch_w = int(32 * scale)
            swatch_h = int(18 * scale)
            for s_i, col in enumerate(pieces_list):
                sx = card_x + int(12 * scale) + s_i * int(38 * scale)
                sy = card_y + int(38 * scale)
                pygame.draw.rect(surface, col, (sx, sy, swatch_w, swatch_h), border_radius=4)
                pygame.draw.rect(surface, (255, 255, 255, 60), (sx, sy, swatch_w, swatch_h), 1, border_radius=4)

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
        draw_text(surface, f"¡Logro Desbloqueado!: {self.achievement_popup}", self.font_small, (255, 255, 255), self._cx(), y + 18)

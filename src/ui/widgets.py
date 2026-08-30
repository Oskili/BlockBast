import pygame


class Button:
    def __init__(self, x, y, w, h, text, font, color=(70, 75, 95), text_color=(240, 240, 240), border_color=None, radius=10):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.color = color
        self.bg_color = color
        self.text_color = text_color
        self.border_color = border_color
        self.radius = radius
        self.hover = False

    def draw(self, surface):
        base_c = getattr(self, "bg_color", self.color)
        rad = self.radius

        # Drop shadow
        shadow_rect = pygame.Rect(self.rect.x + 2, self.rect.y + 3, self.rect.w, self.rect.h)
        pygame.draw.rect(surface, (10, 12, 18, 140), shadow_rect, border_radius=rad)

        # Base button body
        c = tuple(min(v + 30, 255) for v in base_c) if self.hover else base_c
        pygame.draw.rect(surface, c, self.rect, border_radius=rad)

        # Top soft bevel highlight line
        hi_col = tuple(min(v + 45, 255) for v in c)
        pygame.draw.line(surface, hi_col, (self.rect.x + rad, self.rect.y + 1), (self.rect.right - rad, self.rect.y + 1), 1)

        # Border
        b_color = (255, 220, 80) if self.hover else (self.border_color or tuple(min(v + 25, 255) for v in base_c))
        border_w = 2 if self.hover else 1
        pygame.draw.rect(surface, b_color, self.rect, border_w, border_radius=rad)

        # Text with shadow
        txt_color = (255, 255, 255) if self.hover else self.text_color
        sh_txt = self.font.render(self.text, True, (10, 10, 15))
        txt = self.font.render(self.text, True, txt_color)
        tx = self.rect.x + self.rect.w // 2 - txt.get_width() // 2
        ty = self.rect.y + self.rect.h // 2 - txt.get_height() // 2
        surface.blit(sh_txt, (tx + 1, ty + 1))
        surface.blit(txt, (tx, ty))

    def update(self, mx, my):
        self.hover = self.rect.collidepoint(mx, my)
        return self.hover

    def clicked(self, mx, my):
        return self.rect.collidepoint(mx, my)


def draw_text(surface, text, font, color, center_x, y, shadow=False):
    if shadow:
        sh_txt = font.render(text, True, (10, 10, 18))
        surface.blit(sh_txt, (center_x - sh_txt.get_width() // 2 + 2, y + 2))
    txt = font.render(text, True, color)
    surface.blit(txt, (center_x - txt.get_width() // 2, y))

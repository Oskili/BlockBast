import pygame


class Button:
    def __init__(self, x, y, w, h, text, font, color=(70, 75, 95), text_color=(240, 240, 240), border_color=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.color = color
        self.text_color = text_color
        self.border_color = border_color
        self.hover = False

    def draw(self, surface):
        # Drop shadow
        shadow_rect = pygame.Rect(self.rect.x + 2, self.rect.y + 3, self.rect.w, self.rect.h)
        pygame.draw.rect(surface, (15, 15, 25, 120), shadow_rect, border_radius=10)

        # Base button
        c = tuple(min(v + 35, 255) for v in self.color) if self.hover else self.color
        pygame.draw.rect(surface, c, self.rect, border_radius=10)

        # Border
        b_color = (255, 220, 80) if self.hover else (self.border_color or (110, 115, 140))
        border_w = 2 if self.hover else 1
        pygame.draw.rect(surface, b_color, self.rect, border_w, border_radius=10)

        # Text
        txt_color = (255, 255, 255) if self.hover else self.text_color
        txt = self.font.render(self.text, True, txt_color)
        tx = self.rect.x + self.rect.w // 2 - txt.get_width() // 2
        ty = self.rect.y + self.rect.h // 2 - txt.get_height() // 2
        surface.blit(txt, (tx, ty))

    def update(self, mx, my):
        self.hover = self.rect.collidepoint(mx, my)
        return self.hover

    def clicked(self, mx, my):
        return self.rect.collidepoint(mx, my)


def draw_text(surface, text, font, color, center_x, y, shadow=False):
    if shadow:
        sh_txt = font.render(text, True, (10, 10, 15))
        surface.blit(sh_txt, (center_x - sh_txt.get_width() // 2 + 2, y + 2))
    txt = font.render(text, True, color)
    surface.blit(txt, (center_x - txt.get_width() // 2, y))

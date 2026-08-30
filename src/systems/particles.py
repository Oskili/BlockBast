import random
import math
import pygame

NEON_PALETTE = [
    (255, 50, 120),   # Neon Pink / Magenta
    (255, 160, 20),   # Neon Orange
    (255, 235, 40),   # Electric Gold / Yellow
    (30, 255, 150),   # Neon Emerald / Green
    (0, 230, 255),    # Cyan / Electric Blue
    (170, 70, 255),   # Neon Purple / Violet
    (255, 90, 210),   # Hot Rose
]


def get_random_color(base_color=None):
    if base_color and random.random() < 0.45:
        # Subtle variation of base color
        r = max(0, min(255, int(base_color[0] + random.randint(-30, 30))))
        g = max(0, min(255, int(base_color[1] + random.randint(-30, 30))))
        b = max(0, min(255, int(base_color[2] + random.randint(-30, 30))))
        return (r, g, b)
    return random.choice(NEON_PALETTE)


class Particle:
    def __init__(self, x, y, color, speed_mult=1.0, gravity=0.18):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, math.tau)
        speed = random.uniform(2.5, 8.5) * speed_mult
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(0.35, 0.8)
        self.max_life = self.life
        self.size = random.randint(3, 7)
        self.gravity = gravity

    def update(self, dt):
        step = dt * 60
        self.x += self.vx * step
        self.y += self.vy * step
        self.vx *= 0.96
        self.vy = self.vy * 0.96 + self.gravity * step
        self.life -= dt
        self.size = max(1, self.size * (1.0 - dt * 0.8))

    def draw(self, surface):
        if self.life <= 0:
            return
        t = max(0.0, self.life / self.max_life)
        alpha = max(0, min(255, int(t * 255)))
        s_size = int(self.size * 2 + 2)
        s = pygame.Surface((s_size, s_size), pygame.SRCALPHA)
        c = (*self.color[:3], alpha)
        pygame.draw.circle(s, c, (s_size // 2, s_size // 2), max(1, int(self.size)))
        # Bright core
        if self.size > 2:
            pygame.draw.circle(s, (255, 255, 255, int(alpha * 0.8)), (s_size // 2, s_size // 2), max(1, int(self.size * 0.5)))
        surface.blit(s, (int(self.x - s_size // 2), int(self.y - s_size // 2)))

    @property
    def alive(self):
        return self.life > 0


class ConfettiParticle:
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.color = color or random.choice(NEON_PALETTE)
        angle = random.uniform(-math.pi * 0.85, -math.pi * 0.15)
        speed = random.uniform(4.0, 11.0)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.rot = random.uniform(0, math.tau)
        self.rot_speed = random.uniform(6.0, 16.0) * random.choice([-1, 1])
        self.w = random.randint(4, 8)
        self.h = random.randint(3, 6)
        self.life = random.uniform(0.65, 1.25)
        self.max_life = self.life

    def update(self, dt):
        step = dt * 60
        self.x += self.vx * step
        self.y += self.vy * step
        self.vx *= 0.98
        self.vy += 0.28 * step
        self.rot += self.rot_speed * dt
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        t = max(0.0, self.life / self.max_life)
        alpha = max(0, min(255, int(t * 255)))
        # 3D flutter scale
        scale_x = abs(math.cos(self.rot))
        cur_w = max(1, int(self.w * scale_x))
        cur_h = max(1, self.h)
        s = pygame.Surface((cur_w * 2 + 2, cur_h * 2 + 2), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color[:3], alpha), (1, 1, cur_w, cur_h), border_radius=1)
        surface.blit(s, (int(self.x - cur_w // 2), int(self.y - cur_h // 2)))

    @property
    def alive(self):
        return self.life > 0


class ShockwaveRing:
    def __init__(self, x, y, max_radius=35, color=(255, 255, 255), duration=0.28, line_width=4):
        self.x = x
        self.y = y
        self.max_radius = max_radius
        self.color = color
        self.duration = duration
        self.life = duration
        self.line_width = line_width

    def update(self, dt):
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        progress = 1.0 - max(0.0, self.life / self.duration)
        # Ease out cubic
        ease = 1.0 - (1.0 - progress) ** 3
        current_r = max(2, int(self.max_radius * ease))
        alpha = max(0, min(255, int((1.0 - progress) * 230)))
        lw = max(1, int(self.line_width * (1.0 - progress * 0.7)))

        s_size = current_r * 2 + lw * 2 + 4
        s = pygame.Surface((s_size, s_size), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (s_size // 2, s_size // 2), current_r, lw)
        surface.blit(s, (int(self.x - s_size // 2), int(self.y - s_size // 2)))

    @property
    def alive(self):
        return self.life > 0


class LineBeamFlash:
    def __init__(self, rect, color=(255, 255, 255), duration=0.24):
        self.rect = pygame.Rect(rect)
        self.color = color
        self.life = duration
        self.max_life = duration

    def update(self, dt):
        self.life -= dt

    def draw(self, surface):
        if self.life <= 0:
            return
        t = max(0.0, self.life / self.max_life)
        alpha = max(0, min(255, int(t * 240)))
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        # Vibrant colored flash with hot center
        s.fill((*self.color[:3], int(alpha * 0.75)))
        # Inner bright core
        if self.rect.width > 6 and self.rect.height > 6:
            core_rect = pygame.Rect(2, 2, self.rect.width - 4, self.rect.height - 4)
            pygame.draw.rect(s, (255, 255, 255, int(alpha * 0.9)), core_rect, border_radius=2)
        surface.blit(s, self.rect.topleft)

    @property
    def alive(self):
        return self.life > 0


class FloatingText:
    def __init__(self, x, y, text, color, font, duration=0.9, rainbow=False, scale_punch=True):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = font
        self.life = duration
        self.max_life = duration
        self.rainbow = rainbow
        self.scale_punch = scale_punch
        self.timer = 0.0

    def update(self, dt):
        self.y -= 48 * dt
        self.life -= dt
        self.timer += dt

    def draw(self, surface):
        if self.life <= 0:
            return
        progress = 1.0 - max(0.0, self.life / self.max_life)
        alpha = max(0, min(255, int((1.0 - progress ** 2) * 255)))

        # Dynamic rainbow cycle if enabled
        cur_color = self.color
        if self.rainbow:
            hue_idx = int(self.timer * 8) % len(NEON_PALETTE)
            cur_color = NEON_PALETTE[hue_idx]

        # Elastic pop-in scale
        scale = 1.0
        if self.scale_punch and progress < 0.25:
            p_punch = progress / 0.25
            scale = 1.0 + 0.45 * math.sin(p_punch * math.pi)

        # Render text with bold dark outline for crisp dopamine readability
        outline_surf = self.font.render(self.text, True, (15, 15, 25))
        txt_surf = self.font.render(self.text, True, cur_color)

        tw, th = txt_surf.get_size()
        base_s = pygame.Surface((tw + 6, th + 6), pygame.SRCALPHA)

        # Draw 4-way outline
        for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1)]:
            base_s.blit(outline_surf, (ox + 3, oy + 3))
        base_s.blit(txt_surf, (3, 3))

        if scale != 1.0:
            nw = max(1, int((tw + 6) * scale))
            nh = max(1, int((th + 6) * scale))
            base_s = pygame.transform.smoothscale(base_s, (nw, nh))

        base_s.set_alpha(alpha)
        surface.blit(base_s, (int(self.x - base_s.get_width() // 2), int(self.y - base_s.get_height() // 2)))

    @property
    def alive(self):
        return self.life > 0


class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.confetti = []
        self.rings = []
        self.flashes = []
        self.floaters = []

    def emit(self, x, y, color, count=15, speed_mult=1.0):
        for _ in range(count):
            c = get_random_color(color)
            self.particles.append(Particle(x, y, c, speed_mult=speed_mult))

    def emit_placement(self, board_x, board_y, cell_size, cells, piece_color):
        """Juicy reactive sparks and shockwaves when a block is successfully placed."""
        for cx, cy in cells:
            px = board_x + cx * cell_size + cell_size // 2
            py = board_y + cy * cell_size + cell_size // 2
            # 6-8 colorful sparks
            for _ in range(7):
                c = get_random_color(piece_color)
                self.particles.append(Particle(px, py, c, speed_mult=0.75, gravity=0.1))
            # Mini shockwave ring
            self.rings.append(ShockwaveRing(px, py, max_radius=cell_size * 0.65, color=piece_color, duration=0.22, line_width=3))

    def emit_line_clear(self, board_x, board_y, cell_size, cleared_coords, lines_count=1, combo=1):
        """Vibrant multi-color blast, beams, confetti and shockwaves on line clears."""
        # 1. Beams across cleared cells
        for gx, gy in cleared_coords:
            cx = board_x + gx * cell_size + cell_size // 2
            cy = board_y + gy * cell_size + cell_size // 2
            col = random.choice(NEON_PALETTE)
            rect = (board_x + gx * cell_size, board_y + gy * cell_size, cell_size - 1, cell_size - 1)
            self.flashes.append(LineBeamFlash(rect, color=col, duration=0.22))

            # Explosive sparks
            for _ in range(6):
                self.particles.append(Particle(cx, cy, get_random_color(col), speed_mult=1.2))
            # Confetti per block
            for _ in range(3):
                self.confetti.append(ConfettiParticle(cx, cy, random.choice(NEON_PALETTE)))

        # 2. Large expanding shockwaves from the centroid of cleared areas
        if cleared_coords:
            avg_x = sum(board_x + gx * cell_size + cell_size // 2 for gx, gy in cleared_coords) / len(cleared_coords)
            avg_y = sum(board_y + gy * cell_size + cell_size // 2 for gx, gy in cleared_coords) / len(cleared_coords)
            ring_r = cell_size * (2.2 + min(4, lines_count))
            self.rings.append(ShockwaveRing(avg_x, avg_y, max_radius=ring_r, color=(255, 235, 50), duration=0.35, line_width=5))
            if lines_count >= 2 or combo >= 2:
                self.rings.append(ShockwaveRing(avg_x, avg_y, max_radius=ring_r * 1.3, color=(0, 240, 255), duration=0.42, line_width=4))

    def emit_combo_burst(self, x, y, combo_level):
        """Extra celebratory fireworks and confetti shower on combos."""
        count = min(60, 15 + combo_level * 10)
        for _ in range(count):
            self.confetti.append(ConfettiParticle(x + random.randint(-30, 30), y + random.randint(-20, 20)))
            self.particles.append(Particle(x, y, random.choice(NEON_PALETTE), speed_mult=1.5, gravity=0.15))
        self.rings.append(ShockwaveRing(x, y, max_radius=80 + combo_level * 15, color=random.choice(NEON_PALETTE), duration=0.38, line_width=5))

    def emit_all_clear(self, cx, cy):
        """Massive screen-wide celebration on board wipe."""
        for _ in range(80):
            self.confetti.append(ConfettiParticle(cx + random.randint(-150, 150), cy + random.randint(-100, 100)))
        for _ in range(50):
            self.particles.append(Particle(cx, cy, random.choice(NEON_PALETTE), speed_mult=2.0))
        for r in [60, 120, 180, 240]:
            self.rings.append(ShockwaveRing(cx, cy, max_radius=r, color=random.choice(NEON_PALETTE), duration=0.5, line_width=6))

    def emit_line(self, board_offset_x, board_offset_y, cell_size, cells, color):
        """Backwards compatible alias for emit_line_clear."""
        self.emit_line_clear(board_offset_x, board_offset_y, cell_size, cells, lines_count=1, combo=1)

    def emit_text(self, x, y, text, color, font, duration=0.9, rainbow=False, scale_punch=True):
        self.floaters.append(FloatingText(x, y, text, color, font, duration, rainbow=rainbow, scale_punch=scale_punch))

    def update(self, dt):
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

        for c in self.confetti:
            c.update(dt)
        self.confetti = [c for c in self.confetti if c.alive]

        for r in self.rings:
            r.update(dt)
        self.rings = [r for r in self.rings if r.alive]

        for fl in self.flashes:
            fl.update(dt)
        self.flashes = [fl for fl in self.flashes if fl.alive]

        for f in self.floaters:
            f.update(dt)
        self.floaters = [f for f in self.floaters if f.alive]

    def draw(self, surface):
        for fl in self.flashes:
            fl.draw(surface)
        for r in self.rings:
            r.draw(surface)
        for p in self.particles:
            p.draw(surface)
        for c in self.confetti:
            c.draw(surface)
        for f in self.floaters:
            f.draw(surface)


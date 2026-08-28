class Scoring:
    def __init__(self):
        self.score = 0
        self.combo = 0
        self.streak = 0
        self.best_combo = 0

    def reset(self):
        self.score = 0
        self.combo = 0
        self.streak = 0
        self.best_combo = 0

    def on_piece_placed(self):
        self.score += 10

    def on_lines_cleared(self, cells_cleared, lines_count):
        self.combo += 1
        if self.combo > self.best_combo:
            self.best_combo = self.combo
        bonus = 0
        if self.combo >= 5:
            bonus = 50
        elif self.combo >= 3:
            bonus = 20
        points = cells_cleared * 10 * self.combo + bonus
        self.score += points
        return points

    def on_no_lines(self):
        self.combo = 0

import json
import os

DATA_FILE = "data.json"

DEFAULT_STATS = {
    "total_lines_cleared": 0,
    "total_pieces_placed": 0,
    "max_combo": 0,
    "total_playtime_seconds": 0,
    "total_score": 0,
}

DEFAULT_DATA = {
    "highscores": {"classic": 0, "timed": 0, "zen": 0},
    "achievements": {},
    "theme": "classic",
    "games_played": 0,
    "stats": DEFAULT_STATS.copy(),
}


class Storage:
    def __init__(self):
        self.data = {}
        self.load()

    def load(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    self.data = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.data = DEFAULT_DATA.copy()
        else:
            self.data = DEFAULT_DATA.copy()

    def save(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.data, f, indent=2)

    def get_highscore(self, mode):
        return self.data.get("highscores", {}).get(mode, 0)

    def set_highscore(self, mode, score):
        if score > self.get_highscore(mode):
            self.data.setdefault("highscores", {})[mode] = score
            self.save()
            return True
        return False

    def get_achievement(self, key):
        return self.data.get("achievements", {}).get(key, False)

    def unlock_achievement(self, key):
        if not self.get_achievement(key):
            self.data.setdefault("achievements", {})[key] = True
            self.save()
            return True
        return False

    def get_theme(self):
        return self.data.get("theme", "classic")

    def set_theme(self, theme):
        self.data["theme"] = theme
        self.save()

    def get_games_played(self):
        return self.data.get("games_played", 0)

    def increment_games_played(self):
        count = self.get_games_played() + 1
        self.data["games_played"] = count
        self.save()
        return count

    def get_stats(self):
        stats = self.data.setdefault("stats", DEFAULT_STATS.copy())
        for k, v in DEFAULT_STATS.items():
            stats.setdefault(k, v)
        return stats

    def increment_stat(self, key, amount=1):
        stats = self.get_stats()
        stats[key] = stats.get(key, 0) + amount
        self.save()
        return stats[key]

    def update_max_stat(self, key, value):
        stats = self.get_stats()
        if value > stats.get(key, 0):
            stats[key] = value
            self.save()
            return True
        return False

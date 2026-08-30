import json
import os
import tempfile

DATA_FILE = "data.json"
BACKUP_FILE = "data.json.bak"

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
    "completed_challenges": [],
    "theme": "classic",
    "games_played": 0,
    "stats": DEFAULT_STATS.copy(),
}


class Storage:
    def __init__(self):
        self.data = {}
        self.load()

    def load(self):
        # Try loading main data file, fallback to backup if corrupted
        loaded = None
        for path in (DATA_FILE, BACKUP_FILE):
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        loaded = json.load(f)
                        if isinstance(loaded, dict):
                            break
                except (json.JSONDecodeError, IOError):
                    continue

        self.data = loaded if isinstance(loaded, dict) else DEFAULT_DATA.copy()
        # Merge default keys if missing
        for k, v in DEFAULT_DATA.items():
            if k not in self.data:
                self.data[k] = v.copy() if isinstance(v, dict) else v

    def save(self):
        # Atomic write: write to temp file on same filesystem, flush & sync, then os.replace
        dir_name = os.path.dirname(os.path.abspath(DATA_FILE))
        try:
            with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, encoding="utf-8") as tf:
                temp_name = tf.name
                json.dump(self.data, tf, indent=2)
                tf.flush()
                os.fsync(tf.fileno())

            # Update backup before replacing main
            if os.path.exists(DATA_FILE):
                try:
                    os.replace(DATA_FILE, BACKUP_FILE)
                except Exception:
                    pass

            os.replace(temp_name, DATA_FILE)
        except Exception:
            if "temp_name" in locals() and os.path.exists(temp_name):
                try:
                    os.remove(temp_name)
                except Exception:
                    pass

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

    def get_completed_challenges(self):
        return self.data.get("completed_challenges", [])

    def complete_challenge(self, level_id):
        comp = self.data.setdefault("completed_challenges", [])
        if level_id not in comp:
            comp.append(level_id)
            self.save()
            return True
        return False

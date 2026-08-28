import os
import sys
import ctypes

os.environ["SDL_VIDEO_CENTERED"] = "1"

try:
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except Exception:
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
except Exception:
    pass

from src.game import Game

if __name__ == "__main__":
    game = Game()
    game.run()


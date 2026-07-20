"""[Member A] Global constants — keep gameplay tuning here."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
ELEMENTS_DIR = ROOT_DIR / "elements"  # Tiny Swords (Free Pack) art


class Settings:
    TITLE = "Kingdom Defense"
    SCREEN_WIDTH = 960
    SCREEN_HEIGHT = 640
    FPS = 60

    # Colors
    BLACK = (10, 12, 16)
    WHITE = (240, 240, 240)
    UI_BG = (25, 30, 38)
    UI_PANEL = (40, 48, 60)
    GOLD = (230, 190, 60)
    HEART = (220, 70, 70)
    SLOT_FREE = (90, 180, 90)
    SLOT_HOVER = (130, 220, 130)
    SLOT_OCCUPIED = (60, 80, 60)
    RANGE_RING = (80, 140, 220, 60)

    UNIT_SPRITE_SCALE = 2.0  # enemy/soldier art drawn larger than their gameplay hit radius

    DEFAULT_MAP = "level_01"
    FONT_NAME = None  # pygame default
    FONT_SIZE = 22
    HUD_PAD = 12

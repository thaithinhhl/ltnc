"""[Member A] Hằng số toàn cục — chỉnh thông số gameplay ở đây."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
ASSETS_DIR = ROOT_DIR / "assets"
ELEMENTS_DIR = ROOT_DIR / "elements"  # hình ảnh Tiny Swords (Free Pack)


# Lưu trữ toàn bộ cấu hình hằng số của game
class Settings:
    TITLE = "Kingdom Defense"
    SCREEN_WIDTH = 960
    SCREEN_HEIGHT = 640
    FPS = 60

    # Màu sắc
    BLACK = (10, 12, 16)
    WHITE = (240, 240, 240)
    UI_BG = (25, 30, 38)
    UI_PANEL = (40, 48, 60)
    GOLD = (230, 190, 60)
    HEART = (220, 70, 70)
    SLOT_FREE = (72, 138, 76)
    SLOT_HOVER = (108, 176, 110)
    SLOT_OCCUPIED = (42, 56, 42)
    RANGE_RING = (80, 140, 220, 60)

    UNIT_SPRITE_SCALE = 2.0  # hình quái/lính vẽ lớn hơn bán kính va chạm thực tế

    DEFAULT_MAP = "level_01"
    FONT_NAME = None  # mặc định của pygame
    FONT_SIZE = 22
    HUD_PAD = 12

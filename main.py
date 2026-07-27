"""Kingdom Defense — Điểm khởi chạy chính."""

import sys
from pathlib import Path

# Cho phép chạy `python main.py` từ thư mục gốc
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame

from src.core.game import Game
from src.core.settings import Settings


# Khởi tạo game và chạy vòng lặp chính
def main() -> None:
    # Khởi tạo game, cài đặt cửa sổ màn hình và chạy vòng lặp chính của trò chơi
    pygame.init()
    pygame.display.set_caption(Settings.TITLE)
    screen = pygame.display.set_mode((Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT))
    game = Game(screen)
    game.run()
    pygame.quit()


if __name__ == "__main__":
    main()

"""Kingdom Defense — entry point."""

import sys
from pathlib import Path

# Allow `python main.py` from repo root
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pygame

from src.core.game import Game
from src.core.settings import Settings


def main() -> None:
    pygame.init()
    pygame.display.set_caption(Settings.TITLE)
    screen = pygame.display.set_mode((Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT))
    game = Game(screen)
    game.run()
    pygame.quit()


if __name__ == "__main__":
    main()

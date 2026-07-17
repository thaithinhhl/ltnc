"""[Member C] Asset & JSON loading helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pygame

from src.core.settings import ASSETS_DIR, DATA_DIR


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


class AssetStore:
    """Placeholder surfaces until real sprites are dropped into assets/sprites/."""

    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface] = {}
        self.towers = load_json(DATA_DIR / "towers.json")
        self.enemies = load_json(DATA_DIR / "enemies.json")

    def get_image(self, name: str, size: tuple[int, int] = (32, 32), color=(200, 200, 200)) -> pygame.Surface:
        key = f"{name}_{size[0]}x{size[1]}"
        if key in self._images:
            return self._images[key]

        # Try real file first
        for ext in (".png", ".jpg"):
            path = ASSETS_DIR / "sprites" / f"{name}{ext}"
            if path.exists():
                img = pygame.image.load(str(path)).convert_alpha()
                img = pygame.transform.smoothscale(img, size)
                self._images[key] = img
                return img

        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill((*color, 255))
        pygame.draw.rect(surf, (20, 20, 20), surf.get_rect(), 2)
        self._images[key] = surf
        return surf

"""[Member C] Asset & JSON loading helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pygame

from src.core.settings import ASSETS_DIR, DATA_DIR, ELEMENTS_DIR


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


class SpriteSheet:
    """A horizontal strip of equal-width square frames (Tiny Swords convention)."""

    def __init__(self, surface: pygame.Surface) -> None:
        self.sheet = surface
        width, height = surface.get_size()
        self.frame_size = max(1, height)
        self.frame_count = max(1, width // self.frame_size)

    def frame(self, index: int) -> pygame.Surface:
        rect = pygame.Rect((index % self.frame_count) * self.frame_size, 0, self.frame_size, self.frame_size)
        return self.sheet.subsurface(rect)


class AssetStore:
    """Loads gameplay sprites, preferring the Tiny Swords pack in elements/.

    Falls back to a flat placeholder surface whenever a real asset is
    missing, so the game keeps running before/without the art dropped in.
    """

    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface | None] = {}
        self._sheets: dict[str, SpriteSheet | None] = {}
        self.towers = load_json(DATA_DIR / "towers.json")
        self.enemies = load_json(DATA_DIR / "enemies.json")

    # ---- legacy placeholder loader (kept for anything not yet mapped) ----
    def get_image(self, name: str, size: tuple[int, int] = (32, 32), color=(200, 200, 200)) -> pygame.Surface:
        key = f"{name}_{size[0]}x{size[1]}"
        if key in self._images and self._images[key] is not None:
            return self._images[key]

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

    # ---- Tiny Swords pack loaders (elements/) ----
    def _load_raw(self, rel_path: str) -> pygame.Surface | None:
        path = ELEMENTS_DIR / rel_path
        if not path.exists():
            return None
        return pygame.image.load(str(path)).convert_alpha()

    def _scale_to_fit(self, raw: pygame.Surface, max_size: int) -> pygame.Surface:
        w, h = raw.get_size()
        scale = max_size / max(w, h)
        return pygame.transform.smoothscale(raw, (max(1, round(w * scale)), max(1, round(h * scale))))

    def get_sheet(self, rel_path: str) -> SpriteSheet | None:
        if rel_path not in self._sheets:
            raw = self._load_raw(rel_path)
            self._sheets[rel_path] = SpriteSheet(raw) if raw is not None else None
        return self._sheets[rel_path]

    def get_static(self, rel_path: str) -> pygame.Surface | None:
        if rel_path not in self._images:
            self._images[rel_path] = self._load_raw(rel_path)
        return self._images[rel_path]

    def get_unit_frame(
        self,
        faction: str,
        unit: str,
        anim: str,
        size: int,
        fps: float = 6.0,
        flip: bool = False,
        time_offset: float = 0.0,
    ) -> pygame.Surface | None:
        """A live-animated, size x size frame from Units/<faction> Units/<unit>/<unit>_<anim>.png.

        time_offset (seconds) desyncs same-unit instances so a crowd doesn't animate in lockstep.
        """
        sheet = self.get_sheet(f"Units/{faction} Units/{unit}/{unit}_{anim}.png")
        if sheet is None:
            return None
        t = pygame.time.get_ticks() / 1000.0 + time_offset
        index = int(t * fps) % sheet.frame_count
        key = f"unit::{faction}::{unit}::{anim}::{size}::{index}::{flip}"
        if key not in self._images:
            frame = sheet.frame(index)
            if flip:
                frame = pygame.transform.flip(frame, True, False)
            self._images[key] = pygame.transform.smoothscale(frame, (size, size))
        return self._images[key]

    def get_effect_frame(self, rel_path: str, size: int, index: int) -> pygame.Surface | None:
        """One frame (by index) of a Particle FX sheet, scaled to size x size. None past the last frame."""
        sheet = self.get_sheet(rel_path)
        if sheet is None or index >= sheet.frame_count:
            return None
        key = f"effect::{rel_path}::{size}::{index}"
        if key not in self._images:
            self._images[key] = pygame.transform.smoothscale(sheet.frame(index), (size, size))
        return self._images[key]

    def get_building(self, faction: str, building: str, max_size: int) -> pygame.Surface | None:
        """A building sprite scaled so its longest side is max_size (aspect preserved)."""
        key = f"building::{faction}::{building}::{max_size}"
        if key not in self._images:
            raw = self.get_static(f"Buildings/{faction} Buildings/{building}.png")
            self._images[key] = self._scale_to_fit(raw, max_size) if raw is not None else None
        return self._images[key]

    def get_item(self, rel_path: str, max_size: int) -> pygame.Surface | None:
        """A single static image (e.g. an arrow), scaled to fit max_size (aspect preserved)."""
        key = f"item::{rel_path}::{max_size}"
        if key not in self._images:
            raw = self.get_static(rel_path)
            self._images[key] = self._scale_to_fit(raw, max_size) if raw is not None else None
        return self._images[key]

    def get_decoration(
        self, rel_path: str, size: int, fps: float = 0.0, time_offset: float = 0.0
    ) -> pygame.Surface | None:
        """A frame of a decoration sheet, scaled to a size x size square.

        fps=0 freezes on frame 0 (static prop); fps>0 animates it (tree sway, grazing sheep, ...).
        """
        sheet = self.get_sheet(rel_path)
        if sheet is None:
            return None
        if fps > 0:
            t = pygame.time.get_ticks() / 1000.0 + time_offset
            index = int(t * fps) % sheet.frame_count
        else:
            index = 0
        key = f"decor::{rel_path}::{size}::{index}"
        if key not in self._images:
            self._images[key] = pygame.transform.smoothscale(sheet.frame(index), (size, size))
        return self._images[key]

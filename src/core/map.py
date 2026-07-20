"""[Member A] Map: waypoints, path drawing, build slots."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import pygame

from src.core.settings import DATA_DIR, Settings


@dataclass
class BuildSlot:
    id: str
    pos: pygame.Vector2
    occupied: bool = False
    tower: object | None = None
    radius: int = 22

    def contains(self, point: tuple[float, float]) -> bool:
        return self.pos.distance_to(point) <= self.radius


@dataclass
class GameMap:
    name: str
    size: tuple[int, int]
    background_color: tuple[int, int, int]
    path_color: tuple[int, int, int]
    path_width: int
    waypoints: list[pygame.Vector2]
    slots: list[BuildSlot] = field(default_factory=list)
    starting_gold: int = 200
    starting_lives: int = 20

    @classmethod
    def load(cls, map_id: str = Settings.DEFAULT_MAP) -> "GameMap":
        path = DATA_DIR / "maps" / f"{map_id}.json"
        with path.open(encoding="utf-8") as f:
            raw = json.load(f)

        waypoints = [pygame.Vector2(x, y) for x, y in raw["waypoints"]]
        slots = [
            BuildSlot(id=s["id"], pos=pygame.Vector2(s["x"], s["y"]))
            for s in raw["build_slots"]
        ]
        return cls(
            name=raw["name"],
            size=(raw["width"], raw["height"]),
            background_color=tuple(raw["background_color"]),
            path_color=tuple(raw["path_color"]),
            path_width=raw["path_width"],
            waypoints=waypoints,
            slots=slots,
            starting_gold=raw.get("starting_gold", 200),
            starting_lives=raw.get("starting_lives", 20),
        )

    def get_waypoints(self) -> list[pygame.Vector2]:
        return list(self.waypoints)

    def get_build_slots(self) -> list[BuildSlot]:
        return self.slots

    def slot_at(self, pos: tuple[float, float]) -> Optional[BuildSlot]:
        for slot in self.slots:
            if slot.contains(pos):
                return slot
        return None

    _DECORATIONS = (
        # (center_x, center_y, size, relative path under elements/)
        (80, 80, 56, "Terrain/Resources/Wood/Trees/Tree1.png"),
        (900, 520, 60, "Terrain/Resources/Wood/Trees/Tree3.png"),
        (480, 560, 44, "Terrain/Decorations/Bushes/Bushe2.png"),
        (860, 80, 40, "Terrain/Decorations/Rocks/Rock3.png"),
    )

    def draw(self, surface: pygame.Surface, assets=None) -> None:
        surface.fill(self.background_color)
        if len(self.waypoints) >= 2:
            points = [(int(p.x), int(p.y)) for p in self.waypoints]
            pygame.draw.lines(surface, self.path_color, False, points, self.path_width)
            # softer edge
            pygame.draw.lines(surface, (140, 100, 50), False, points, max(2, self.path_width // 6))

        # decorations: real Tiny Swords sprites, falling back to a green blob
        for cx, cy, size, rel_path in self._DECORATIONS:
            img = assets.get_decoration(rel_path, size) if assets else None
            if img is not None:
                surface.blit(img, img.get_rect(center=(cx, cy)))
            else:
                pygame.draw.circle(surface, (40, 100, 40), (cx, cy), size // 2)

        for slot in self.slots:
            color = Settings.SLOT_OCCUPIED if slot.occupied else Settings.SLOT_FREE
            pygame.draw.circle(surface, color, (int(slot.pos.x), int(slot.pos.y)), slot.radius)
            pygame.draw.circle(surface, (20, 40, 20), (int(slot.pos.x), int(slot.pos.y)), slot.radius, 2)

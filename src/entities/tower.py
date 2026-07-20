"""[Member B] Tower types: archer, mage, artillery, barracks."""

from __future__ import annotations

import pygame

from src.entities.projectile import Projectile
from src.entities.soldier import Soldier
from src.systems.combat import find_target


class Tower(pygame.sprite.Sprite):
    def __init__(self, tower_id: str, data: dict, slot, assets=None) -> None:
        super().__init__()
        self.tower_id = tower_id
        self.data = dict(data)
        self.slot = slot
        self.pos = pygame.Vector2(slot.pos)
        self.level = 1
        self.assets = assets

        self.range = float(data["range"])
        self.damage = float(data["damage"])
        self.fire_rate = float(data["fire_rate"])
        self.aoe_radius = float(data.get("aoe_radius", 0))
        self.is_barracks = bool(data.get("barracks", False))
        self.color = tuple(data.get("color", (120, 120, 120)))
        self.cost = int(data["cost"])
        self.faction = data.get("faction")
        self.building = data.get("building")

        self._cooldown = 0.0
        self.soldiers: list[Soldier] = []

        self.image = self._build_image()
        self.rect = self.image.get_rect(center=self.pos)

        if self.is_barracks:
            self._spawn_soldiers()

    def _build_image(self) -> pygame.Surface:
        if self.assets and self.faction and self.building:
            sprite = self.assets.get_building(self.faction, self.building, 60)
            if sprite is not None:
                return sprite

        size = 36
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.color, (4, 4, size - 8, size - 8), border_radius=6)
        pygame.draw.rect(surf, (20, 20, 20), (4, 4, size - 8, size - 8), 2, border_radius=6)
        return surf

    @classmethod
    def create(cls, tower_id: str, slot, tower_catalog: dict, assets=None) -> "Tower":
        return cls(tower_id, tower_catalog[tower_id], slot, assets)

    def _spawn_soldiers(self) -> None:
        count = int(self.data.get("soldier_count", 3))
        hp = float(self.data.get("soldier_hp", 40))
        unit = self.data.get("soldier_unit", "Warrior")
        # Place soldiers toward the nearest path-ish offset (simple fan)
        offsets = [(-18, 28), (0, 36), (18, 28)]
        for i in range(count):
            ox, oy = offsets[i % len(offsets)]
            soldier = Soldier(
                self.pos + pygame.Vector2(ox, oy),
                hp=hp,
                damage=self.damage,
                assets=self.assets,
                faction=self.faction,
                unit=unit,
            )
            self.soldiers.append(soldier)

    def upgrade(self) -> None:
        self.level += 1
        self.damage *= 1.35
        self.range *= 1.08
        if self.fire_rate > 0:
            self.fire_rate = max(0.25, self.fire_rate * 0.9)

    def sell_value(self) -> int:
        refund = float(self.data.get("sell_refund", 0.5))
        return int(self.cost * refund + (self.level - 1) * 20 * refund)

    def update(
        self,
        dt: float,
        enemies: pygame.sprite.Group,
        projectile_group: pygame.sprite.Group,
        soldier_group: pygame.sprite.Group,
    ) -> int:
        """Update tower. Returns gold earned this frame (from soldiers/kills)."""
        gold = 0
        self._cooldown = max(0.0, self._cooldown - dt)

        if self.is_barracks:
            # Ensure soldiers are in the group
            for s in self.soldiers:
                if s.alive_flag and s not in soldier_group:
                    soldier_group.add(s)
            for s in list(self.soldiers):
                if s.alive_flag:
                    gold += s.update(dt, enemies)
            return gold

        if self._cooldown > 0 or self.fire_rate <= 0:
            return 0

        target = find_target(self.pos, enemies, self.range)
        if target is None:
            return 0

        proj_kind = self.data.get("projectile")
        color = {
            "arrow": (240, 220, 80),
            "bolt": (160, 120, 255),
            "bomb": (255, 120, 40),
        }.get(proj_kind, (240, 220, 80))

        sprite = None
        if proj_kind == "arrow" and self.assets and self.faction:
            sprite = self.assets.get_item(f"Units/{self.faction} Units/Archer/Arrow.png", 28)

        proj = Projectile(
            origin=self.pos,
            target=target,
            damage=self.damage,
            speed=380 if self.aoe_radius == 0 else 260,
            color=color,
            aoe_radius=self.aoe_radius,
            radius=6 if self.aoe_radius else 4,
            image=sprite,
        )
        projectile_group.add(proj)
        self._cooldown = self.fire_rate
        return 0

    def draw_range(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(
            overlay,
            (80, 140, 220, 50),
            (int(self.pos.x), int(self.pos.y)),
            int(self.range),
        )
        surface.blit(overlay, (0, 0))

"""[Member B] Projectiles: arrow/bolt (single target) and bomb (AoE)."""

from __future__ import annotations

import pygame

from src.systems.combat import apply_aoe_damage, apply_damage


class Projectile(pygame.sprite.Sprite):
    def __init__(
        self,
        origin: pygame.Vector2,
        target,
        damage: float,
        speed: float = 320,
        color: tuple[int, int, int] = (240, 220, 80),
        aoe_radius: float = 0,
        radius: int = 5,
    ) -> None:
        super().__init__()
        self.pos = pygame.Vector2(origin)
        self.target = target
        self.damage = damage
        self.speed = speed
        self.aoe_radius = aoe_radius
        self.radius = radius
        self.color = color
        self.alive_flag = True
        self.gold_earned = 0

        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (radius, radius), radius)
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, dt: float, enemies: pygame.sprite.Group) -> None:
        if not self.alive_flag:
            return

        # Retarget position; if target died, fly to last known / despawn
        if self.target is not None and getattr(self.target, "alive_flag", False):
            dest = self.target.pos
        else:
            self.kill()
            self.alive_flag = False
            return

        direction = dest - self.pos
        dist = direction.length()
        step = self.speed * dt
        if dist <= step or dist < self.radius + getattr(self.target, "radius", 8):
            self._impact(enemies)
            return

        self.pos += direction.normalize() * step
        self.rect.center = (int(self.pos.x), int(self.pos.y))

    def _impact(self, enemies: pygame.sprite.Group) -> None:
        if self.aoe_radius > 0:
            self.gold_earned = apply_aoe_damage(self.pos, enemies, self.aoe_radius, self.damage)
        elif self.target is not None and getattr(self.target, "alive_flag", False):
            self.gold_earned = apply_damage(self.target, self.damage)
        self.alive_flag = False
        self.kill()

"""[Member B] Barracks soldiers — stand near path and block one enemy."""

from __future__ import annotations

import pygame

from src.systems.combat import apply_damage


class Soldier(pygame.sprite.Sprite):
    def __init__(
        self,
        pos: pygame.Vector2,
        hp: float = 40,
        damage: float = 10,
        attack_rate: float = 0.7,
        engage_range: float = 36,
    ) -> None:
        super().__init__()
        self.home = pygame.Vector2(pos)
        self.pos = pygame.Vector2(pos)
        self.max_hp = hp
        self.hp = hp
        self.damage = damage
        self.attack_rate = attack_rate
        self.engage_range = engage_range
        self._cooldown = 0.0
        self.target = None
        self.alive_flag = True
        self.radius = 10

        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (220, 210, 160), (10, 10), 9)
        pygame.draw.circle(self.image, (60, 50, 30), (10, 10), 9, 2)
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, dt: float, enemies: pygame.sprite.Group) -> int:
        """Returns gold earned if this soldier killed something."""
        gold = 0
        if not self.alive_flag:
            return 0

        self._cooldown = max(0.0, self._cooldown - dt)

        # Drop dead/invalid target
        if self.target is not None and (
            not getattr(self.target, "alive_flag", False)
            or self.target.blocked_by is not self
        ):
            if self.target is not None and getattr(self.target, "blocked_by", None) is self:
                self.target.blocked_by = None
            self.target = None

        if self.target is None:
            self.target = self._acquire(enemies)
            if self.target is not None:
                self.target.blocked_by = self

        if self.target is not None:
            # Stay near enemy
            direction = self.target.pos - self.pos
            if direction.length() > 12:
                self.pos += direction.normalize() * 60 * dt
            if self._cooldown <= 0:
                gold = apply_damage(self.target, self.damage)
                self._cooldown = self.attack_rate
                # Enemy hits back lightly
                self.hp -= 4
                if self.hp <= 0:
                    self._die()
        else:
            # Return home
            home_dir = self.home - self.pos
            if home_dir.length() > 2:
                self.pos += home_dir.normalize() * 50 * dt

        self.rect.center = (int(self.pos.x), int(self.pos.y))
        return gold

    def _acquire(self, enemies: pygame.sprite.Group):
        best = None
        best_d = self.engage_range
        for enemy in enemies:
            if not getattr(enemy, "alive_flag", True):
                continue
            if getattr(enemy, "blocked_by", None) is not None:
                continue
            d = self.home.distance_to(enemy.pos)
            if d <= best_d:
                best_d = d
                best = enemy
        return best

    def _die(self) -> None:
        self.alive_flag = False
        if self.target is not None and getattr(self.target, "blocked_by", None) is self:
            self.target.blocked_by = None
        self.kill()

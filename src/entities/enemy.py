"""[Member B] Enemies follow waypoints; expose path_progress for targeting."""

from __future__ import annotations

import pygame


class Enemy(pygame.sprite.Sprite):
    def __init__(
        self,
        enemy_id: str,
        data: dict,
        waypoints: list[pygame.Vector2],
        assets=None,
    ) -> None:
        super().__init__()
        self.enemy_id = enemy_id
        self.name = data["name"]
        self.max_hp = float(data["hp"])
        self.hp = self.max_hp
        self.speed = float(data["speed"])
        self.armor = float(data.get("armor", 0))
        self.reward = int(data.get("reward", 0))
        self.radius = int(data.get("radius", 12))
        self.color = tuple(data.get("color", (200, 80, 80)))
        self.faction = data.get("faction")
        self.unit = data.get("unit")
        self.assets = assets

        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.wp_index = 0
        self.pos = pygame.Vector2(self.waypoints[0])
        self.path_progress = 0.0
        self.alive_flag = True
        self.blocked_by: object | None = None  # Soldier engagement

        size = self.radius * 2
        self._fallback = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(self._fallback, self.color, (self.radius, self.radius), self.radius)
        pygame.draw.circle(self._fallback, (20, 20, 20), (self.radius, self.radius), self.radius, 2)

        self.image = self._current_sprite(size)
        self.rect = self.image.get_rect(center=self.pos)

    def _current_sprite(self, size: int) -> pygame.Surface:
        if self.assets and self.faction and self.unit:
            sprite = self.assets.get_unit_frame(self.faction, self.unit, "Idle", size)
            if sprite is not None:
                return sprite
        return self._fallback

    def kill_reward(self) -> None:
        self.alive_flag = False
        self.kill()

    def reach_end(self) -> bool:
        return self.wp_index >= len(self.waypoints) - 1 and self.pos.distance_to(self.waypoints[-1]) < 4

    def update(self, dt: float) -> None:
        if not self.alive_flag:
            return

        self.image = self._current_sprite(self.radius * 2)

        blocked = self.blocked_by is not None and getattr(self.blocked_by, "alive_flag", False)
        finished = self.wp_index >= len(self.waypoints) - 1

        if not blocked and not finished:
            target = self.waypoints[self.wp_index + 1]
            direction = target - self.pos
            dist = direction.length()
            if dist < 1e-3:
                self.wp_index += 1
            else:
                step = self.speed * dt
                if step >= dist:
                    self.pos = pygame.Vector2(target)
                    self.wp_index += 1
                    self.path_progress = float(self.wp_index)
                else:
                    self.pos += direction.normalize() * step
                    segment = (self.waypoints[self.wp_index + 1] - self.waypoints[self.wp_index]).length()
                    traveled = (self.pos - self.waypoints[self.wp_index]).length()
                    self.path_progress = self.wp_index + (traveled / segment if segment else 0)

        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))

    def draw_hp(self, surface: pygame.Surface) -> None:
        if self.hp >= self.max_hp:
            return
        bar_w = max(20, self.radius * 2)
        bar_h = 4
        x = int(self.pos.x - bar_w / 2)
        y = int(self.pos.y - self.radius - 10)
        ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(surface, (40, 40, 40), (x, y, bar_w, bar_h))
        color = (80, 200, 80) if ratio > 0.4 else (220, 70, 70)
        pygame.draw.rect(surface, color, (x, y, int(bar_w * ratio), bar_h))

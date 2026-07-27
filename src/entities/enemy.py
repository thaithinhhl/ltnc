"""[Member B] Quái đi theo các điểm mốc đường đi; cung cấp path_progress để nhắm mục tiêu."""

from __future__ import annotations

import random

import pygame

from src.core.settings import Settings
from src.entities.effect import Effect

_DEATH_EFFECT = "Particle FX/Dust_02.png"


# Quản lý quái vật, chỉ số và hành vi di chuyển
class Enemy(pygame.sprite.Sprite):
    # Khởi tạo quái vật với các chỉ số từ dữ liệu JSON
    def __init__(
        self,
        enemy_id: str,
        data: dict,
        waypoints: list[pygame.Vector2],
        assets=None,
        effects_group=None,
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
        self.effects_group = effects_group
        self._anim_offset = random.uniform(0.0, 5.0)
        self._facing_left = False

        self.waypoints = [pygame.Vector2(p) for p in waypoints]
        self.wp_index = 0
        self.pos = pygame.Vector2(self.waypoints[0])
        self.path_progress = 0.0
        self.alive_flag = True
        self.blocked_by: object | None = None  # lính đang giao chiến với quái này

        # sprite được vẽ lớn hơn bán kính va chạm thực tế, chỉ để dễ nhìn hơn
        size = max(1, int(self.radius * 2 * Settings.UNIT_SPRITE_SCALE))
        self._sprite_size = size
        self._fallback = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(self._fallback, self.color, (size // 2, size // 2), size // 2)
        pygame.draw.circle(self._fallback, (20, 20, 20), (size // 2, size // 2), size // 2, 2)

        self.image = self._current_sprite(size, "Idle")
        self.rect = self.image.get_rect(center=self.pos)

    # Trích xuất khung hình animation hiện tại của quái vật
    def _current_sprite(self, size: int, anim: str) -> pygame.Surface:
        if self.assets and self.faction and self.unit:
            fps = 10.0 if anim == "Run" else 6.0
            sprite = self.assets.get_unit_frame(
                self.faction, self.unit, anim, size, fps=fps, flip=self._facing_left, time_offset=self._anim_offset
            )
            if sprite is not None:
                return sprite
        return self._fallback

    # Tiêu diệt quái, tạo hiệu ứng và trả về tiền thưởng
    def kill_reward(self) -> None:
        self.alive_flag = False
        if self.assets is not None and self.effects_group is not None:
            effect = Effect(self.pos, _DEATH_EFFECT, self.assets, size=max(24, int(self.radius * 2.2)), fps=20.0)
            self.effects_group.add(effect)
        self.kill()

    # Kiểm tra xem quái đã đi đến cuối đường chưa
    def reach_end(self) -> bool:
        return self.wp_index >= len(self.waypoints) - 1 and self.pos.distance_to(self.waypoints[-1]) < 4

    # Cập nhật di chuyển quái vật theo đường đi waypoint
    def update(self, dt: float) -> None:
        if not self.alive_flag:
            return

        blocked = self.blocked_by is not None and getattr(self.blocked_by, "alive_flag", False)
        finished = self.wp_index >= len(self.waypoints) - 1
        moving = not blocked and not finished

        if moving:
            target = self.waypoints[self.wp_index + 1]
            direction = target - self.pos
            dist = direction.length()
            if dist < 1e-3:
                self.wp_index += 1
            else:
                if abs(direction.x) > 1e-2:
                    self._facing_left = direction.x < 0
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

        self.image = self._current_sprite(self._sprite_size, "Run" if moving else "Idle")
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))

    # Vẽ thanh máu hiển thị phía trên đầu quái
    def draw_hp(self, surface: pygame.Surface) -> None:
        if self.hp >= self.max_hp:
            return
        bar_w = max(20, self._sprite_size)
        bar_h = 4
        x = int(self.pos.x - bar_w / 2)
        y = int(self.pos.y - self._sprite_size // 2 - 10)
        ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(surface, (40, 40, 40), (x, y, bar_w, bar_h))
        color = (80, 200, 80) if ratio > 0.4 else (220, 70, 70)
        pygame.draw.rect(surface, color, (x, y, int(bar_w * ratio), bar_h))

"""[Member B] Lính từ doanh trại — đứng gần đường đi và chặn một con quái."""

from __future__ import annotations

import random

import pygame

from src.core.settings import Settings
from src.entities.effect import Effect
from src.systems.combat import apply_damage

_HIT_EFFECT = "Particle FX/Dust_02.png"


# Quản lý lính gác của tháp, chạy chặn và chém quái
class Soldier(pygame.sprite.Sprite):
    # Khởi tạo lính với vị trí đứng và chỉ số sinh tồn
    def __init__(
        self,
        pos: pygame.Vector2,
        hp: float = 40,
        damage: float = 10,
        attack_rate: float = 0.7,
        engage_range: float = 36,
        assets=None,
        faction: str | None = None,
        unit: str | None = None,
    ) -> None:
        super().__init__()
        self.home = pygame.Vector2(pos)
        self.pos = pygame.Vector2(pos)
        self.hp = hp
        self.damage = damage
        self.attack_rate = attack_rate
        self.engage_range = engage_range
        self._cooldown = 0.0
        self.target = None
        self.alive_flag = True
        self.radius = 10
        self.assets = assets
        self.faction = faction
        self.unit = unit
        self._anim_offset = random.uniform(0.0, 5.0)
        self._facing_left = False
        self._swing_count = 0

        # sprite được vẽ lớn hơn bán kính va chạm thực tế, chỉ để dễ nhìn hơn
        size = max(1, int(self.radius * 2 * Settings.UNIT_SPRITE_SCALE))
        self._sprite_size = size
        self._fallback = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(self._fallback, (220, 210, 160), (size // 2, size // 2), size // 2 - 1)
        pygame.draw.circle(self._fallback, (60, 50, 30), (size // 2, size // 2), size // 2 - 1, 2)

        self.image = self._current_sprite(size, "Idle")
        self.rect = self.image.get_rect(center=self.pos)

    def _current_sprite(self, size: int, anim: str) -> pygame.Surface:
        if self.assets and self.faction and self.unit:
            fps = {"Run": 10.0, "Attack1": 12.0, "Attack2": 12.0}.get(anim, 6.0)
            sprite = self.assets.get_unit_frame(
                self.faction, self.unit, anim, size, fps=fps, flip=self._facing_left, time_offset=self._anim_offset
            )
            if sprite is not None:
                return sprite
            if anim != "Idle":
                sprite = self.assets.get_unit_frame(
                    self.faction, self.unit, "Idle", size, fps=6.0, flip=self._facing_left, time_offset=self._anim_offset
                )
                if sprite is not None:
                    return sprite
        return self._fallback

    # Lính tìm quái, chạy tới tấn công và nhận sát thương
    def update(self, dt: float, enemies: pygame.sprite.Group, effects_group=None) -> int:
        """Trả về số vàng kiếm được nếu lính này giết được gì đó."""
        gold = 0
        if not self.alive_flag:
            return 0

        self._cooldown = max(0.0, self._cooldown - dt)

        # Bỏ mục tiêu đã chết/không còn hợp lệ. Điều kiện "blocked_by is not self" là phòng hộ
        # cho trường hợp target bị thay đổi blocked_by từ nơi khác trong lúc lính đang chặn
        if self.target is not None and (
            not getattr(self.target, "alive_flag", False)
            or self.target.blocked_by is not self
        ):
            if getattr(self.target, "blocked_by", None) is self:
                self.target.blocked_by = None
            self.target = None

        if self.target is None:
            self.target = self._acquire(enemies)
            if self.target is not None:
                self.target.blocked_by = self

        anim = "Idle"
        landed_hit = False

        if self.target is not None:
            direction = self.target.pos - self.pos
            if abs(direction.x) > 1e-2:
                self._facing_left = direction.x < 0
            if direction.length() > 12:
                self.pos += direction.normalize() * 60 * dt
                anim = "Run"
            else:
                anim = "Attack1" if self._swing_count % 2 == 0 else "Attack2"
            if self._cooldown <= 0:
                gold = apply_damage(self.target, self.damage)
                self._cooldown = self.attack_rate
                self._swing_count += 1
                landed_hit = True
                # Quái đánh trả nhẹ
                self.hp -= 4
                if self.hp <= 0:
                    self._die()
        else:
            # Trở về vị trí gốc
            home_dir = self.home - self.pos
            if home_dir.length() > 2:
                if abs(home_dir.x) > 1e-2:
                    self._facing_left = home_dir.x < 0
                self.pos += home_dir.normalize() * 50 * dt
                anim = "Run"

        self.image = self._current_sprite(self._sprite_size, anim)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))

        if landed_hit and effects_group is not None and self.assets is not None and self.target is not None:
            effects_group.add(Effect(self.target.pos, _HIT_EFFECT, self.assets, size=22, fps=20.0))

        return gold

    # Quét tìm quái vật gần nhất chưa bị ai chặn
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

    # Hủy bỏ lính khi máu cạn kiệt
    def _die(self) -> None:
        self.alive_flag = False
        if self.target is not None and getattr(self.target, "blocked_by", None) is self:
            self.target.blocked_by = None
        self.kill()

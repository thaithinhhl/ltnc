"""[Member B] Đạn: mũi tên/tia (nhắm một mục tiêu) và bom (sát thương diện rộng)."""

from __future__ import annotations

import pygame

from src.entities.effect import Effect
from src.systems.combat import apply_aoe_damage, apply_damage


# Quản lý đạn bắn ra từ tháp (đơn mục tiêu hoặc nổ lan)
class Projectile(pygame.sprite.Sprite):
    # Khởi tạo viên đạn với sát thương và mục tiêu nhắm tới
    def __init__(
        self,
        origin: pygame.Vector2,
        target,
        damage: float,
        speed: float = 320,
        color: tuple[int, int, int] = (240, 220, 80),
        aoe_radius: float = 0,
        radius: int = 5,
        image: pygame.Surface | None = None,
        assets=None,
        effects_group=None,
        impact_effect: tuple[str, int, float] | None = None,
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
        self.assets = assets
        self.effects_group = effects_group
        self.impact_effect = impact_effect

        self._base_image = image
        self.image = image if image is not None else self._flat_dot()
        self.rect = self.image.get_rect(center=self.pos)

    def _flat_dot(self) -> pygame.Surface:
        surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, self.color, (self.radius, self.radius), self.radius)
        return surf

    # Đạn bay đuổi theo mục tiêu, gây sát thương khi va chạm
    def update(self, dt: float, enemies: pygame.sprite.Group) -> None:
        if not self.alive_flag:
            return

        # Cập nhật lại vị trí mục tiêu; nếu mục tiêu đã chết thì đạn biến mất ngay (không bay tiếp)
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

        if self._base_image is not None and dist > 1e-3:
            angle = -direction.angle_to(pygame.Vector2(1, 0))
            self.image = pygame.transform.rotate(self._base_image, angle)

        self.pos += direction.normalize() * step
        self.rect = self.image.get_rect(center=self.pos)

    # Xử lý gây sát thương và tạo hiệu ứng cháy nổ
    def _impact(self, enemies: pygame.sprite.Group) -> None:
        # Bom nổ theo tọa độ va chạm (self.pos) nên vẫn gây sát thương dù target ban đầu đã
        # chết trước đó; đạn thường thì chỉ gây sát thương nếu target vẫn còn sống — có chủ đích
        if self.aoe_radius > 0:
            self.gold_earned = apply_aoe_damage(self.pos, enemies, self.aoe_radius, self.damage)
        elif self.target is not None and getattr(self.target, "alive_flag", False):
            self.gold_earned = apply_damage(self.target, self.damage)

        if self.impact_effect and self.effects_group is not None and self.assets is not None:
            rel_path, size, fps = self.impact_effect
            self.effects_group.add(Effect(self.pos, rel_path, self.assets, size=size, fps=fps))

        self.alive_flag = False
        self.kill()

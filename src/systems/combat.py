"""[Member B] Các hàm hỗ trợ nhắm mục tiêu và áp dụng sát thương."""

from __future__ import annotations

from typing import Optional

import pygame


# Tìm quái vật trong tầm bắn, ưu tiên con đi xa nhất
def find_target(
    origin: pygame.Vector2,
    enemies: pygame.sprite.Group,
    range_px: float,
    prefer_furthest_along_path: bool = True,
) -> Optional[pygame.sprite.Sprite]:
    best = None
    best_key = -1.0
    r2 = range_px * range_px
    for enemy in enemies:
        if not getattr(enemy, "alive_flag", True):
            continue
        offset = enemy.pos - origin
        if offset.length_squared() > r2:
            continue
        if prefer_furthest_along_path:
            key = getattr(enemy, "path_progress", 0.0)
        else:
            key = -offset.length_squared()
        if key > best_key:
            best_key = key
            best = enemy
    return best


# Trừ giáp, trừ máu quái, trả về tiền nếu giết được
def apply_damage(enemy, raw_damage: float) -> int:
    """Áp dụng sát thương có tính giáp. Trả về vàng thưởng nếu hạ gục, ngược lại trả về 0."""
    armor = getattr(enemy, "armor", 0)
    dealt = max(1, int(raw_damage - armor))
    enemy.hp -= dealt
    if enemy.hp <= 0:
        enemy.kill_reward()
        return getattr(enemy, "reward", 0)
    return 0


# Gây sát thương lan cho tất cả quái lọt vào vùng nổ
def apply_aoe_damage(
    center: pygame.Vector2,
    enemies: pygame.sprite.Group,
    radius: float,
    raw_damage: float,
) -> int:
    total_gold = 0
    r2 = radius * radius
    for enemy in list(enemies):
        if (enemy.pos - center).length_squared() <= r2:
            total_gold += apply_damage(enemy, raw_damage)
    return total_gold

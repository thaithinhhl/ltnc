"""[Member B] Các loại trụ: cung thủ, pháp sư, pháo binh, doanh trại."""

from __future__ import annotations

import pygame

from src.entities.projectile import Projectile
from src.entities.soldier import Soldier
from src.systems.combat import find_target

# loại đạn -> (đường dẫn tương đối Particle FX, kích thước, fps) phát khi va chạm
IMPACT_EFFECTS = {
    "arrow": ("Particle FX/Dust_01.png", 28, 18.0),
    "bolt": ("Particle FX/Fire_01.png", 34, 16.0),
    "bomb": ("Particle FX/Explosion_01.png", 72, 18.0),
}


# Quản lý trụ phòng thủ, bắn quái hoặc sinh lính
class Tower(pygame.sprite.Sprite):
    MAX_LEVEL = 3
    # cấp độ -> phe (faction) skin: trụ đổi hình dáng rõ rệt khi lên cấp
    LEVEL_FACTIONS = {1: "Black", 2: "Blue", 3: "Yellow"}

    # Khởi tạo trụ với các thông số cấp độ và sát thương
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
        self.faction = self.LEVEL_FACTIONS[self.level]
        self.building = data.get("building")

        self._cooldown = 0.0
        self.soldiers: list[Soldier] = []

        self._refresh_image()

        if self.is_barracks:
            self._spawn_soldiers()

    # Nạp hình ảnh công trình tương ứng với hệ phái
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

    # Làm mới lại đồ hoạ trụ sau khi nâng cấp
    def _refresh_image(self) -> None:
        self.image = self._build_image()
        # canh giữa tại ô đặt, đẩy lên một chút để công trình không trông như bị lún
        nudge = int(self.image.get_height() * 0.12)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y) - nudge))

    @classmethod
    # Lớp khởi tạo Factory pattern cho trụ
    def create(cls, tower_id: str, slot, tower_catalog: dict, assets=None) -> "Tower":
        return cls(tower_id, tower_catalog[tower_id], slot, assets)

    # Khởi tạo 3 lính phòng thủ đối với tháp Barracks
    def _spawn_soldiers(self) -> None:
        count = int(self.data.get("soldier_count", 3))
        hp = float(self.data.get("soldier_hp", 40))
        unit = self.data.get("soldier_unit", "Warrior")
        # Đặt lính theo các vị trí lệch gần đường đi (kiểu quạt đơn giản)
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

    # Kiểm tra trụ còn có thể nâng cấp không
    def can_upgrade(self) -> bool:
        return self.level < self.MAX_LEVEL

    # Lấy giá tiền nâng cấp theo cấp độ hiện tại
    def upgrade_cost(self) -> int:
        base = int(self.data.get("upgrade_cost", 50))
        return base * self.level

    # Nâng cấp trụ, tăng sát thương, đổi hình ảnh
    def upgrade(self) -> bool:
        """Lên cấp (tối đa 3): tốc độ bắn nhanh hơn, thêm chút sát thương/tầm bắn, và đổi skin Đen -> Xanh dương -> Vàng."""
        if not self.can_upgrade():
            return False
        self.level += 1
        self.damage *= 1.2
        self.range *= 1.06
        if self.fire_rate > 0:
            self.fire_rate = max(0.15, self.fire_rate * 0.8)

        self.faction = self.LEVEL_FACTIONS.get(self.level, self.faction)
        self._refresh_image()
        for soldier in self.soldiers:
            soldier.faction = self.faction
        return True

    # Lấy số tiền thu về khi bán trụ
    def sell_value(self) -> int:
        refund = float(self.data.get("sell_refund", 0.5))
        return int(self.cost * refund + (self.level - 1) * 20 * refund)

    # Giảm cooldown và tìm quái nhắm bắn
    def update(
        self,
        dt: float,
        enemies: pygame.sprite.Group,
        projectile_group: pygame.sprite.Group,
        soldier_group: pygame.sprite.Group,
        effects_group: pygame.sprite.Group | None = None,
    ) -> int:
        """Cập nhật trụ. Trả về số vàng kiếm được trong khung hình này (từ lính/hạ gục quái)."""
        gold = 0
        self._cooldown = max(0.0, self._cooldown - dt)

        if self.is_barracks:
            # Đảm bảo lính đã có trong group
            for s in self.soldiers:
                if s.alive_flag and s not in soldier_group:
                    soldier_group.add(s)
            for s in list(self.soldiers):
                if s.alive_flag:
                    gold += s.update(dt, enemies, effects_group)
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
            assets=self.assets,
            effects_group=effects_group,
            impact_effect=IMPACT_EFFECTS.get(proj_kind),
        )
        projectile_group.add(proj)
        self._cooldown = self.fire_rate
        return 0

    # Vẽ vòng tròn hiển thị tầm bắn của trụ
    def draw_range(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.circle(
            overlay,
            (80, 140, 220, 50),
            (int(self.pos.x), int(self.pos.y)),
            int(self.range),
        )
        surface.blit(overlay, (0, 0))

"""[Member A] Bản đồ: các điểm mốc đường đi, vẽ đường, ô đặt trụ."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import ClassVar, Optional

import pygame

from src.core.settings import DATA_DIR, Settings


def _smooth_path(
    points: list[pygame.Vector2], corner_radius: float = 26, samples_per_corner: int = 8
) -> list[pygame.Vector2]:
    """Giữ các đoạn giữa các điểm mốc thẳng (góc vuông), chỉ bo tròn một đoạn ngắn
    hai bên mỗi khúc cua bên trong bằng đường cong bezier bậc hai, để con đường trông
    như đường đất gấp khúc chỉ được làm mềm ở góc — không phải đường cong hoàn toàn.
    Dùng chung cho cả di chuyển và vẽ, nên quái luôn đi đúng theo đường đã vẽ."""
    if len(points) < 3:
        return list(points)

    smoothed: list[pygame.Vector2] = [points[0]]
    for i in range(1, len(points) - 1):
        p0, p1, p2 = points[i - 1], points[i], points[i + 1]
        in_vec = p1 - p0
        out_vec = p2 - p1
        in_len, out_len = in_vec.length(), out_vec.length()
        r = min(corner_radius, in_len / 2, out_len / 2)
        if r <= 1e-3:
            smoothed.append(p1)
            continue

        a = p1 - in_vec.normalize() * r
        b = p1 + out_vec.normalize() * r
        smoothed.append(a)
        for step in range(1, samples_per_corner + 1):
            t = step / samples_per_corner
            x = (1 - t) ** 2 * a.x + 2 * (1 - t) * t * p1.x + t**2 * b.x
            y = (1 - t) ** 2 * a.y + 2 * (1 - t) * t * p1.y + t**2 * b.y
            smoothed.append(pygame.Vector2(x, y))
    smoothed.append(points[-1])
    return smoothed


@dataclass
# Định nghĩa ô vị trí để xây tháp phòng thủ
class BuildSlot:
    id: str
    pos: pygame.Vector2
    occupied: bool = False
    tower: object | None = None
    radius: int = 22

    # Kiểm tra xem toạ độ click có nằm trong ô này không
    def contains(self, point: tuple[float, float]) -> bool:
        return self.pos.distance_to(point) <= self.radius


@dataclass
# Quản lý bản đồ, đường đi, và các ô xây tháp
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
    # Đọc tệp json để tải dữ liệu bản đồ
    def load(cls, map_id: str = Settings.DEFAULT_MAP) -> "GameMap":
        path = DATA_DIR / "maps" / f"{map_id}.json"
        with path.open(encoding="utf-8") as f:
            raw = json.load(f)

        waypoints = _smooth_path([pygame.Vector2(x, y) for x, y in raw["waypoints"]])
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

    # Lấy danh sách toạ độ đường đi
    def get_waypoints(self) -> list[pygame.Vector2]:
        return list(self.waypoints)

    # Lấy danh sách ô xây tháp
    def get_build_slots(self) -> list[BuildSlot]:
        return self.slots

    # Tìm ô xây tháp tại toạ độ click chuột
    def slot_at(self, pos: tuple[float, float]) -> Optional[BuildSlot]:
        for slot in self.slots:
            if slot.contains(pos):
                return slot
        return None

    _DECORATIONS = (
        # (center_x, center_y, size, đường dẫn tương đối trong elements/, fps hoạt ảnh, độ lệch thời gian)
        # fps=0 -> vật thể tĩnh; fps>0 -> hoạt ảnh lặp (cây đung đưa, cừu gặm cỏ, ...)
        (80, 80, 56, "Terrain/Resources/Wood/Trees/Tree1.png", 0.0, 0.0),
        (900, 520, 60, "Terrain/Resources/Wood/Trees/Tree3.png", 0.0, 0.0),
        (480, 560, 44, "Terrain/Decorations/Bushes/Bushe2.png", 3.5, 0.4),
        (860, 80, 40, "Terrain/Decorations/Rocks/Rock3.png", 0.0, 0.0),
        (40, 200, 38, "Terrain/Decorations/Bushes/Bushe1.png", 3.5, 0.9),
        (180, 40, 34, "Terrain/Decorations/Rocks/Rock2.png", 0.0, 0.0),
        (620, 50, 36, "Terrain/Resources/Wood/Trees/Tree2.png", 0.0, 0.0),
        (30, 460, 34, "Terrain/Decorations/Rocks/Rock4.png", 0.0, 0.0),
        (150, 580, 40, "Terrain/Decorations/Bushes/Bushe4.png", 3.5, 1.7),
        (860, 420, 42, "Terrain/Resources/Meat/Sheep/Sheep_Idle.png", 4.0, 0.5),
        (760, 560, 30, "Terrain/Resources/Gold/Gold Stones/Gold Stone 2.png", 0.0, 0.0),
        (430, 30, 26, "Terrain/Resources/Gold/Gold Stones/Gold Stone 4.png", 0.0, 0.0),
    )

    # đá nhỏ viền dọc theo đường đi, luân phiên hai bên, xoay vòng để đa dạng
    _PATH_ROCKS = (
        "Terrain/Decorations/Rocks/Rock1.png",
        "Terrain/Decorations/Rocks/Rock2.png",
        "Terrain/Decorations/Rocks/Rock4.png",
    )

    # Vẽ nền cỏ, đường đất, đồ trang trí và ô xây tháp
    def draw(self, surface: pygame.Surface, assets=None, mouse_pos: tuple[int, int] | None = None) -> None:
        self._draw_ground(surface)
        self._draw_path(surface, assets)

        # vật trang trí: sprite thật từ Tiny Swords (một số có hoạt ảnh), nếu không có thì vẽ hình tròn xanh thay thế
        for cx, cy, size, rel_path, fps, offset in self._DECORATIONS:
            img = assets.get_decoration(rel_path, size, fps, offset) if assets else None
            if img is not None:
                surface.blit(img, img.get_rect(center=(cx, cy)))
            else:
                pygame.draw.circle(surface, (30, 55, 35), (cx, cy), size // 2)

        for slot in self.slots:
            self._draw_slot(surface, slot, mouse_pos)

        surface.blit(self._get_vignette(self.size), (0, 0))

    _TILE_SIZE = 64
    _vignette_cache: ClassVar[dict[tuple[int, int], pygame.Surface]] = {}

    def _draw_ground(self, surface: pygame.Surface) -> None:
        """Tô màu phẳng sẽ trông đơn điệu và nhạt nhòa; kẻ ca-rô mờ hai tông màu cùng
        sắc tối tạo cảm giác cỏ loang lổ, sờn cũ mà không cần ảnh texture nền thật."""
        base = self.background_color
        alt = tuple(max(0, c - 9) for c in base)
        w, h = self.size
        tile = self._TILE_SIZE
        for ty in range(0, h, tile):
            row = ty // tile
            for tx in range(0, w, tile):
                col = tx // tile
                color = alt if (row + col) % 2 == 0 else base
                surface.fill(color, (tx, ty, tile, tile))

    @classmethod
    def _get_vignette(cls, size: tuple[int, int]) -> pygame.Surface:
        """Làm tối mềm các góc để bản đồ có cảm giác ánh sáng trầm hơn, bớt phẳng.

        Chỉ dựng một lần cho mỗi kích thước bản đồ ở độ phân giải thấp (vòng lặp
        từng pixel rẻ) rồi phóng to mượt và cache lại, nên vẽ lại nhiều lần không tốn gì thêm.
        """
        if size not in cls._vignette_cache:
            w, h = size
            small_w, small_h = max(1, w // 10), max(1, h // 10)
            small = pygame.Surface((small_w, small_h), pygame.SRCALPHA)
            cx, cy = small_w / 2, small_h / 2
            max_dist = (cx ** 2 + cy ** 2) ** 0.5
            for y in range(small_h):
                for x in range(small_w):
                    dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                    t = min(1.0, dist / max_dist)
                    alpha = int(max(0.0, t - 0.35) / 0.65 * 110)
                    small.set_at((x, y), (0, 0, 0, alpha))
            cls._vignette_cache[size] = pygame.transform.smoothscale(small, (w, h))
        return cls._vignette_cache[size]

    @staticmethod
    # Vẽ đường cong mềm mại không gãy khúc
    def _draw_thick_polyline(surface: pygame.Surface, points, color, width: int) -> None:
        """pygame.draw.lines để lại khe hở ở các khớp nối gấp khi vẽ nét dày; vá mỗi
        khớp nối bằng một hình tròn đặc để đường cong/gấp khúc hiện thành một dải liền mạch."""
        pygame.draw.lines(surface, color, False, points, width)
        radius = width // 2
        for p in points:
            pygame.draw.circle(surface, color, p, radius)

    # Vẽ đường đi với nhiều lớp màu tạo cảm giác tự nhiên
    def _draw_path(self, surface: pygame.Surface, assets) -> None:
        if len(self.waypoints) < 2:
            return
        points = [(int(p.x), int(p.y)) for p in self.waypoints]
        w = self.path_width

        # đường đất nhiều lớp: viền tối -> màu nền -> vệt giữa sáng hơn do mòn
        self._draw_thick_polyline(surface, points, (52, 38, 24), w + 8)
        self._draw_thick_polyline(surface, points, self.path_color, w)
        self._draw_thick_polyline(surface, points, (140, 116, 82), max(4, w // 3))

        self._scatter_path_rocks(surface, points, w, assets)

    # Rải sỏi đá trang trí ngẫu nhiên ven đường
    def _scatter_path_rocks(self, surface: pygame.Surface, points, path_width: int, assets) -> None:
        if assets is None:
            return
        spacing = 150
        offset = path_width / 2 + 14
        side = 1
        idx = 0
        carry = 0.0
        for a, b in zip(points, points[1:]):
            a_v, b_v = pygame.Vector2(a), pygame.Vector2(b)
            seg = b_v - a_v
            length = seg.length()
            if length < 1:
                continue
            direction = seg.normalize()
            perp = pygame.Vector2(-direction.y, direction.x)
            dist = spacing - carry
            while dist < length:
                point = a_v + direction * dist
                pos = point + perp * (offset * side)
                img = assets.get_decoration(self._PATH_ROCKS[idx % len(self._PATH_ROCKS)], 20)
                if img is not None:
                    surface.blit(img, img.get_rect(center=(int(pos.x), int(pos.y))))
                idx += 1
                side *= -1
                dist += spacing
            carry = length - (dist - spacing)

    # Vẽ hiển thị bệ đá xây tháp tuỳ trạng thái
    def _draw_slot(self, surface: pygame.Surface, slot: BuildSlot, mouse_pos) -> None:
        cx, cy, r = int(slot.pos.x), int(slot.pos.y), slot.radius
        hovered = not slot.occupied and mouse_pos is not None and slot.contains(mouse_pos)

        if slot.occupied:
            pad_color = Settings.SLOT_OCCUPIED
        elif hovered:
            pad_color = Settings.SLOT_HOVER
        else:
            pad_color = Settings.SLOT_FREE

        pygame.draw.circle(surface, (35, 28, 18), (cx, cy), r + 4)       # bóng trên nền đất
        pygame.draw.circle(surface, (120, 95, 60), (cx, cy), r + 1)      # vòng nền gỗ/đá
        pygame.draw.circle(surface, pad_color, (cx, cy), r - 3)          # phần đệm thể hiện trạng thái
        pygame.draw.circle(surface, (20, 40, 20), (cx, cy), r, 2)        # viền ngoài
        if hovered:
            pygame.draw.circle(surface, Settings.SLOT_HOVER, (cx, cy), r + 6, 2)

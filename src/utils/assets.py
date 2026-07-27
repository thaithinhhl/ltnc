"""[Member C] Các hàm hỗ trợ tải asset & JSON."""

from __future__ import annotations

import json
from pathlib import Path

import pygame

from src.core.settings import ASSETS_DIR, DATA_DIR, ELEMENTS_DIR


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


# Đọc và cắt tấm ảnh lớn chứa nhiều khung hình nhỏ
class SpriteSheet:
    """Một dải ngang gồm các khung hình vuông cùng độ rộng (theo quy ước Tiny Swords)."""

    def __init__(self, surface: pygame.Surface) -> None:
        self.sheet = surface
        width, height = surface.get_size()
        self.frame_size = max(1, height)
        self.frame_count = max(1, width // self.frame_size)

    def frame(self, index: int) -> pygame.Surface:
        rect = pygame.Rect((index % self.frame_count) * self.frame_size, 0, self.frame_size, self.frame_size)
        return self.sheet.subsurface(rect)


# Trình quản lý tài nguyên, nạp và lưu đệm hình ảnh
class AssetStore:
    """Tải sprite gameplay, ưu tiên dùng bộ Tiny Swords trong elements/.

    Nếu thiếu asset thật thì dùng surface trơn thay thế, để game vẫn
    chạy được kể cả khi chưa có (hoặc không có) hình ảnh thật.
    """

    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface | None] = {}
        self._sheets: dict[str, SpriteSheet | None] = {}
        self.towers = load_json(DATA_DIR / "towers.json")
        self.enemies = load_json(DATA_DIR / "enemies.json")

    # ---- bộ tải placeholder cũ (giữ lại cho những gì chưa được ánh xạ) ----
    def get_image(self, name: str, size: tuple[int, int] = (32, 32), color=(200, 200, 200)) -> pygame.Surface:
        key = f"{name}_{size[0]}x{size[1]}"
        if key in self._images and self._images[key] is not None:
            return self._images[key]

        for ext in (".png", ".jpg"):
            path = ASSETS_DIR / "sprites" / f"{name}{ext}"
            if path.exists():
                img = pygame.image.load(str(path)).convert_alpha()
                img = pygame.transform.smoothscale(img, size)
                self._images[key] = img
                return img

        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill((*color, 255))
        pygame.draw.rect(surf, (20, 20, 20), surf.get_rect(), 2)
        self._images[key] = surf
        return surf

    # ---- bộ tải cho bộ Tiny Swords (elements/) ----
    def _load_raw(self, rel_path: str) -> pygame.Surface | None:
        path = ELEMENTS_DIR / rel_path
        if not path.exists():
            return None
        return pygame.image.load(str(path)).convert_alpha()

    def _scale_to_fit(self, raw: pygame.Surface, max_size: int) -> pygame.Surface:
        w, h = raw.get_size()
        scale = max_size / max(w, h)
        return pygame.transform.smoothscale(raw, (max(1, round(w * scale)), max(1, round(h * scale))))

    def get_sheet(self, rel_path: str) -> SpriteSheet | None:
        if rel_path not in self._sheets:
            raw = self._load_raw(rel_path)
            self._sheets[rel_path] = SpriteSheet(raw) if raw is not None else None
        return self._sheets[rel_path]

    def get_static(self, rel_path: str) -> pygame.Surface | None:
        if rel_path not in self._images:
            self._images[rel_path] = self._load_raw(rel_path)
        return self._images[rel_path]

    # Lấy ảnh động của lính/quái theo khung thời gian
    def get_unit_frame(
        self,
        faction: str,
        unit: str,
        anim: str,
        size: int,
        fps: float = 6.0,
        flip: bool = False,
        time_offset: float = 0.0,
    ) -> pygame.Surface | None:
        """Một khung hình kích thước size x size, có hoạt ảnh trực tiếp, lấy từ
        Units/<faction> Units/<unit>/<unit>_<anim>.png.

        time_offset (giây) làm lệch thời gian giữa các thực thể cùng loại, để một
        nhóm đơn vị không hoạt ảnh đồng bộ y hệt nhau.
        """
        sheet = self.get_sheet(f"Units/{faction} Units/{unit}/{unit}_{anim}.png")
        if sheet is None:
            return None
        t = pygame.time.get_ticks() / 1000.0 + time_offset
        index = int(t * fps) % sheet.frame_count
        key = f"unit::{faction}::{unit}::{anim}::{size}::{index}::{flip}"
        if key not in self._images:
            frame = sheet.frame(index)
            if flip:
                frame = pygame.transform.flip(frame, True, False)
            self._images[key] = pygame.transform.smoothscale(frame, (size, size))
        return self._images[key]

    def get_effect_frame(self, rel_path: str, size: int, index: int) -> pygame.Surface | None:
        """Một khung hình (theo index) của sheet Particle FX, co giãn về size x size. Trả về None nếu vượt quá khung cuối."""
        sheet = self.get_sheet(rel_path)
        if sheet is None or index >= sheet.frame_count:
            return None
        key = f"effect::{rel_path}::{size}::{index}"
        if key not in self._images:
            self._images[key] = pygame.transform.smoothscale(sheet.frame(index), (size, size))
        return self._images[key]

    def get_building(self, faction: str, building: str, max_size: int) -> pygame.Surface | None:
        """Sprite công trình được co giãn sao cho cạnh dài nhất bằng max_size (giữ tỉ lệ)."""
        key = f"building::{faction}::{building}::{max_size}"
        if key not in self._images:
            raw = self.get_static(f"Buildings/{faction} Buildings/{building}.png")
            self._images[key] = self._scale_to_fit(raw, max_size) if raw is not None else None
        return self._images[key]

    def get_item(self, rel_path: str, max_size: int) -> pygame.Surface | None:
        """Một ảnh tĩnh đơn lẻ (ví dụ mũi tên), co giãn cho vừa max_size (giữ tỉ lệ)."""
        key = f"item::{rel_path}::{max_size}"
        if key not in self._images:
            raw = self.get_static(rel_path)
            self._images[key] = self._scale_to_fit(raw, max_size) if raw is not None else None
        return self._images[key]

    def get_decoration(
        self, rel_path: str, size: int, fps: float = 0.0, time_offset: float = 0.0
    ) -> pygame.Surface | None:
        """Một khung hình của sheet trang trí, co giãn về hình vuông size x size.

        fps=0 giữ nguyên khung 0 (vật thể tĩnh); fps>0 tạo hoạt ảnh (cây đung đưa, cừu gặm cỏ, ...).
        """
        sheet = self.get_sheet(rel_path)
        if sheet is None:
            return None
        if fps > 0:
            t = pygame.time.get_ticks() / 1000.0 + time_offset
            index = int(t * fps) % sheet.frame_count
        else:
            index = 0
        key = f"decor::{rel_path}::{size}::{index}"
        if key not in self._images:
            self._images[key] = pygame.transform.smoothscale(sheet.frame(index), (size, size))
        return self._images[key]

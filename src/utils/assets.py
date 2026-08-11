"""[Member C] Các hàm hỗ trợ tải asset & JSON."""

from __future__ import annotations

import json
from pathlib import Path

import pygame

from src.core.settings import DATA_DIR, ELEMENTS_DIR


def load_json(path: Path) -> dict:
    # Đọc file JSON từ ổ đĩa
    with path.open(encoding="utf-8") as f:
        return json.load(f)


class SpriteSheet:
    # Cắt dải ảnh ngang thành nhiều khung hình vuông bằng nhau
    def __init__(self, surface: pygame.Surface) -> None:
        self.sheet = surface
        width, height = surface.get_size()
        self.frame_size = max(1, height)              # cạnh mỗi khung = chiều cao ảnh
        self.frame_count = max(1, width // self.frame_size)  # số khung trong dải

    def frame(self, index: int) -> pygame.Surface:
        # Cắt và trả về khung thứ index
        rect = pygame.Rect((index % self.frame_count) * self.frame_size, 0, self.frame_size, self.frame_size)
        return self.sheet.subsurface(rect)


class AssetStore:
    # Kho ảnh trung tâm, cache vào RAM để tránh đọc ổ đĩa nhiều lần
    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface | None] = {}  # ảnh đã scale/cắt
        self._sheets: dict[str, SpriteSheet | None] = {}     # sprite sheet gốc
        self.towers = load_json(DATA_DIR / "towers.json")
        self.enemies = load_json(DATA_DIR / "enemies.json")

    def _load_raw(self, rel_path: str) -> pygame.Surface | None:
        # Tải ảnh thô từ elements/; trả None nếu không tìm thấy
        path = ELEMENTS_DIR / rel_path
        if not path.exists():
            return None
        return pygame.image.load(str(path)).convert_alpha()

    def _scale_to_fit(self, raw: pygame.Surface, max_size: int) -> pygame.Surface:
        # Co giãn giữ tỉ lệ, cạnh dài nhất = max_size
        w, h = raw.get_size()
        scale = max_size / max(w, h)
        return pygame.transform.smoothscale(raw, (max(1, round(w * scale)), max(1, round(h * scale))))

    def get_sheet(self, rel_path: str) -> SpriteSheet | None:
        # Lấy SpriteSheet từ cache hoặc tải mới
        if rel_path not in self._sheets:
            raw = self._load_raw(rel_path)
            self._sheets[rel_path] = SpriteSheet(raw) if raw is not None else None
        return self._sheets[rel_path]

    def get_static(self, rel_path: str) -> pygame.Surface | None:
        # Lấy ảnh tĩnh từ cache hoặc tải mới (không scale)
        if rel_path not in self._images:
            self._images[rel_path] = self._load_raw(rel_path)
        return self._images[rel_path]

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
        # Lấy khung hoạt ảnh lính/quái theo thời gian thực; flip khi đi trái
        # time_offset lệch pha animation theo từng instance, để nhiều lính/quái cùng loại
        # không chạy animation đồng bộ y hệt nhau khi cùng dùng pygame.time.get_ticks()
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
        # Lấy khung hiệu ứng hạt theo index; trả None khi hết khung (animation kết thúc)
        # Khác với get_unit_frame/get_decoration (loop vô hạn qua modulo), hàm này KHÔNG loop —
        # caller (Effect) tự tăng index và dựa vào giá trị None để biết khi nào tự kill()
        sheet = self.get_sheet(rel_path)
        if sheet is None or index >= sheet.frame_count:
            return None
        key = f"effect::{rel_path}::{size}::{index}"
        if key not in self._images:
            self._images[key] = pygame.transform.smoothscale(sheet.frame(index), (size, size))
        return self._images[key]

    def get_building(self, faction: str, building: str, max_size: int) -> pygame.Surface | None:
        # Lấy ảnh tháp đã scale; đường dẫn: Buildings/{faction} Buildings/{building}.png
        key = f"building::{faction}::{building}::{max_size}"
        if key not in self._images:
            raw = self.get_static(f"Buildings/{faction} Buildings/{building}.png")
            self._images[key] = self._scale_to_fit(raw, max_size) if raw is not None else None
        return self._images[key]

    def get_item(self, rel_path: str, max_size: int) -> pygame.Surface | None:
        # Lấy ảnh vật phẩm nhỏ (mũi tên...) đã scale
        key = f"item::{rel_path}::{max_size}"
        if key not in self._images:
            raw = self.get_static(rel_path)
            self._images[key] = self._scale_to_fit(raw, max_size) if raw is not None else None
        return self._images[key]

    def get_decoration(
        self, rel_path: str, size: int, fps: float = 0.0, time_offset: float = 0.0
    ) -> pygame.Surface | None:
        # Lấy khung trang trí bản đồ; fps=0 thì ảnh tĩnh, fps>0 thì hoạt ảnh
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

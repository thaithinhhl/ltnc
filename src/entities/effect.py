"""[Member B] Hiệu ứng hạt chạy một lần (nổ/bụi/lửa) lấy từ các sheet Particle FX."""

from __future__ import annotations

import pygame


# Hiệu ứng hình ảnh ngắn hạn (cháy nổ, khói bụi)
class Effect(pygame.sprite.Sprite):
    def __init__(
        self,
        pos: pygame.Vector2,
        rel_path: str,
        assets,
        size: int = 48,
        fps: float = 16.0,
    ) -> None:
        super().__init__()
        self.pos = pygame.Vector2(pos)
        self.assets = assets
        self.rel_path = rel_path
        self.size = size
        self.fps = fps
        self._elapsed = 0.0

        frame = assets.get_effect_frame(rel_path, size, 0)
        # Thiếu asset thì âm thầm dùng surface 1x1 trong suốt thay vì lỗi, để game vẫn chạy được
        self.image = frame if frame is not None else pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=self.pos)

    # Cập nhật chạy qua các khung hình rồi tự biến mất
    def update(self, dt: float) -> None:
        self._elapsed += dt
        frame = self.assets.get_effect_frame(self.rel_path, self.size, int(self._elapsed * self.fps))
        if frame is None:
            self.kill()
            return
        self.image = frame
        self.rect = self.image.get_rect(center=self.pos)

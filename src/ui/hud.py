"""[Member C] Thanh trạng thái góc trên bên trái: mạng sống / vàng / đợt quái."""

from __future__ import annotations

import pygame

from src.core.settings import Settings


# Bảng thông tin góc trái hiển thị mạng, vàng, số wave
class HUD:
    def __init__(self) -> None:
        self.font = pygame.font.Font(Settings.FONT_NAME, Settings.FONT_SIZE)
        self.small = pygame.font.Font(Settings.FONT_NAME, 18)

    # Vẽ chấm tròn màu đại diện icon mạng (đỏ) và vàng (vàng), không dùng ảnh icon thật
    def draw(
        self,
        surface: pygame.Surface,
        lives: int,
        gold: int,
        wave_index: int,
        wave_total: int,
        hint: str = "",
    ) -> None:
        pad = Settings.HUD_PAD
        panel = pygame.Rect(pad, pad, 280, 86)
        pygame.draw.rect(surface, Settings.UI_PANEL, panel, border_radius=10)
        pygame.draw.rect(surface, (70, 80, 100), panel, 2, border_radius=10)

        # Mạng sống
        pygame.draw.circle(surface, Settings.HEART, (pad + 28, pad + 28), 10)
        lives_s = self.font.render(str(lives), True, Settings.WHITE)
        surface.blit(lives_s, (pad + 46, pad + 16))

        # Vàng
        pygame.draw.circle(surface, Settings.GOLD, (pad + 28, pad + 60), 10)
        gold_s = self.font.render(str(gold), True, Settings.GOLD)
        surface.blit(gold_s, (pad + 46, pad + 48))

        # Đợt quái
        wave_s = self.font.render(f"Wave {wave_index}/{wave_total}", True, Settings.WHITE)
        surface.blit(wave_s, (pad + 130, pad + 30))

        if hint:
            # Đặt hint ở mép dưới màn hình (tách khỏi panel góc trên) để không đè lên thanh build menu
            hint_s = self.small.render(hint, True, (200, 210, 220))
            surface.blit(hint_s, (pad, Settings.SCREEN_HEIGHT - 36))

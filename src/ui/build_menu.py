"""[Member C] Thanh xây dựng phía dưới — chọn loại trụ bằng phím hoặc click chuột."""

from __future__ import annotations

import pygame

from src.core.settings import Settings


TOWER_ORDER = ["archer", "mage", "artillery", "barracks"]
HOTKEYS = {
    pygame.K_1: "archer",
    pygame.K_2: "mage",
    pygame.K_3: "artillery",
    pygame.K_4: "barracks",
}


# Thanh giao diện chọn tháp để xây ở dưới đáy màn hình
class BuildMenu:
    def __init__(self, tower_catalog: dict) -> None:
        self.catalog = tower_catalog
        self.selected_tower_id: str | None = "archer"
        self.font = pygame.font.Font(Settings.FONT_NAME, 18)
        self.small = pygame.font.Font(Settings.FONT_NAME, 14)
        self._buttons: list[tuple[pygame.Rect, str]] = []

    # Xử lý ấn phím hoặc click chọn tháp
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key in HOTKEYS:
            self.selected_tower_id = HOTKEYS[event.key]
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, tid in self._buttons:
                if rect.collidepoint(event.pos):
                    self.selected_tower_id = tid

    # Vẽ các nút hiển thị tên tháp, giá tiền và mẹo chơi
    def draw(self, surface: pygame.Surface) -> None:
        bar_h = 78
        bar = pygame.Rect(0, Settings.SCREEN_HEIGHT - bar_h, Settings.SCREEN_WIDTH, bar_h)
        pygame.draw.rect(surface, Settings.UI_BG, bar)
        pygame.draw.line(
            surface,
            (70, 80, 100),
            (0, Settings.SCREEN_HEIGHT - bar_h),
            (Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT - bar_h),
            2,
        )

        self._buttons.clear()
        x = 24
        y = Settings.SCREEN_HEIGHT - bar_h + 12
        for i, tid in enumerate(TOWER_ORDER):
            data = self.catalog[tid]
            rect = pygame.Rect(x, y, 150, 54)
            selected = tid == self.selected_tower_id
            bg = (55, 90, 70) if selected else Settings.UI_PANEL
            pygame.draw.rect(surface, bg, rect, border_radius=8)
            pygame.draw.rect(surface, tuple(data["color"]), rect, 3 if selected else 1, border_radius=8)

            label = self.font.render(f"{i + 1}. {data['name']}", True, Settings.WHITE)
            cost = self.small.render(f"{data['cost']}g", True, Settings.GOLD)
            surface.blit(label, (rect.x + 10, rect.y + 8))
            surface.blit(cost, (rect.x + 10, rect.y + 30))
            self._buttons.append((rect, tid))
            x += 162

        # x giữ nguyên giá trị cuối của vòng for phía trên (cố ý), để dòng tip luôn nằm
        # ngay bên phải nút tháp cuối cùng
        tip = self.small.render(
            "SPACE: next wave  |  Click green slot to build  |  Click tower + U: upgrade  |  ESC: menu",
            True,
            (180, 190, 200),
        )
        surface.blit(tip, (x + 8, y + 20))

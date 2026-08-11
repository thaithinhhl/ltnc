"""[Member C] Menu chính và màn hình thắng/thua."""

from __future__ import annotations

import pygame

from src.core.settings import Settings


# Giao diện chờ ban đầu của trò chơi
class MainMenu:
    def __init__(self) -> None:
        self.title_font = pygame.font.Font(Settings.FONT_NAME, 56)
        self.font = pygame.font.Font(Settings.FONT_NAME, 28)
        self.small = pygame.font.Font(Settings.FONT_NAME, 18)
        self.start_rect = pygame.Rect(0, 0, 220, 56)

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Trả về 'start' khi người chơi bắt đầu ván chơi."""
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            return "start"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.start_rect.collidepoint(event.pos):
                return "start"
        return None

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((35, 70, 40))
        # trang trí đường đi
        pygame.draw.lines(
            surface,
            (150, 110, 60),
            False,
            [(0, 400), (200, 400), (200, 220), (500, 220), (500, 480), (960, 480)],
            36,
        )

        title = self.title_font.render(Settings.TITLE, True, Settings.WHITE)
        subtitle = self.small.render("2D Tower Defense — Python + Pygame", True, (210, 220, 200))
        surface.blit(title, title.get_rect(center=(Settings.SCREEN_WIDTH // 2, 180)))
        surface.blit(subtitle, subtitle.get_rect(center=(Settings.SCREEN_WIDTH // 2, 240)))

        self.start_rect.center = (Settings.SCREEN_WIDTH // 2, 340)
        pygame.draw.rect(surface, (70, 140, 80), self.start_rect, border_radius=10)
        pygame.draw.rect(surface, Settings.WHITE, self.start_rect, 2, border_radius=10)
        label = self.font.render("Play", True, Settings.WHITE)
        surface.blit(label, label.get_rect(center=self.start_rect.center))

        help_lines = [
            "1-4 select tower   |   Click slot to build",
            "SPACE start wave   |   Protect the core!",
        ]
        for i, line in enumerate(help_lines):
            t = self.small.render(line, True, (200, 210, 200))
            surface.blit(t, t.get_rect(center=(Settings.SCREEN_WIDTH // 2, 430 + i * 28)))


# Màn hình hiển thị thắng hoặc thua ở cuối game
class EndScreen:
    def __init__(self) -> None:
        self.font = pygame.font.Font(Settings.FONT_NAME, 48)
        self.small = pygame.font.Font(Settings.FONT_NAME, 22)

    def handle_event(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_SPACE):
            return "menu"
        # Cố ý nhận bất kỳ nút chuột ở bất kỳ vị trí nào (khác MainMenu cần click đúng nút Play)
        # vì màn hình này không có nút bấm cụ thể, chỉ cần người chơi thao tác để đóng lại
        if event.type == pygame.MOUSEBUTTONDOWN:
            return "menu"
        return None

    def draw(self, surface: pygame.Surface, won: bool, score: int, gold: int) -> None:
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))

        title = "VICTORY" if won else "DEFEAT"
        color = (120, 220, 120) if won else (230, 90, 90)
        t = self.font.render(title, True, color)
        surface.blit(t, t.get_rect(center=(Settings.SCREEN_WIDTH // 2, 220)))

        info = self.small.render(f"Score {score}   |   Gold left {gold}", True, Settings.WHITE)
        surface.blit(info, info.get_rect(center=(Settings.SCREEN_WIDTH // 2, 300)))

        hint = self.small.render("Click or press Enter to return to menu", True, (200, 200, 200))
        surface.blit(hint, hint.get_rect(center=(Settings.SCREEN_WIDTH // 2, 360)))

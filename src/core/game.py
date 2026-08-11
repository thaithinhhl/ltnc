"""[Member A] Điều phối game: các trạng thái, xử lý input, thứ tự update/draw."""

from __future__ import annotations

from enum import Enum, auto
from pathlib import Path

import pygame

from src.core.map import GameMap
from src.core.settings import Settings
from src.entities.tower import Tower
from src.systems.economy import Economy
from src.systems.wave_manager import WaveManager, WaveState
from src.ui.build_menu import BuildMenu
from src.ui.hud import HUD
from src.ui.menu import EndScreen, MainMenu
from src.utils.assets import AssetStore


# Định nghĩa các trạng thái của game: Menu, Chơi, Thắng, Thua
class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    WIN = auto()
    LOSE = auto()


# Lớp chính quản lý toàn bộ vòng lặp và logic trò chơi
class Game:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MENU

        self.assets = AssetStore()
        self.main_menu = MainMenu()
        self.end_screen = EndScreen()
        self.hud = HUD()

        # Được khởi tạo trong start_level()
        self.level: GameMap | None = None
        self.economy: Economy | None = None
        self.waves: WaveManager | None = None
        self.build_menu: BuildMenu | None = None

        self.enemies = pygame.sprite.Group()
        self.towers = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.soldiers = pygame.sprite.Group()
        self.effects = pygame.sprite.Group()
        self.selected_tower: Tower | None = None
        self._upgrade_button_rect: pygame.Rect | None = None

        self._score_path = Path(__file__).resolve().parents[2] / "score.txt"

    # Bắt đầu một màn chơi mới, khởi tạo lại quái và tháp
    def start_level(self, map_id: str = Settings.DEFAULT_MAP) -> None:
        self.level = GameMap.load(map_id)
        self.economy = Economy(self.level.starting_gold, self.level.starting_lives)
        self.enemies.empty()
        self.towers.empty()
        self.projectiles.empty()
        self.soldiers.empty()
        self.effects.empty()
        self.selected_tower = None
        self._upgrade_button_rect = None

        for slot in self.level.slots:
            slot.occupied = False

        self.waves = WaveManager(
            enemy_data=self.assets.enemies,
            waypoints=self.level.get_waypoints(),
            enemy_group=self.enemies,
            assets=self.assets,
            effects_group=self.effects,
        )
        self.waves.on_enemy_escaped = self._on_enemy_escaped
        self.build_menu = BuildMenu(self.assets.towers)
        self.state = GameState.PLAYING

    # Xử lý khi quái lọt vào căn cứ: trừ mạng và kiểm tra thua
    def _on_enemy_escaped(self) -> None:
        # assert dựa vào bất biến: các field này luôn non-None khi state == PLAYING (xem __init__)
        assert self.economy is not None
        alive = self.economy.lose_life(1)
        if not alive:
            self.state = GameState.LOSE
            self._export_score()

    # Vòng lặp game chính xử lý input, update và render
    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(Settings.FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()

    # Xử lý sự kiện bàn phím và chuột từ người chơi
    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            if self.state == GameState.MENU:
                action = self.main_menu.handle_event(event)
                if action == "start":
                    self.start_level()
                continue

            if self.state in (GameState.WIN, GameState.LOSE):
                action = self.end_screen.handle_event(event)
                if action == "menu":
                    self.state = GameState.MENU
                continue

            # Đang chơi
            assert self.build_menu is not None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = GameState.MENU
                    continue
                if event.key == pygame.K_SPACE:
                    self.waves.start_next_wave()
                if event.key == pygame.K_u:
                    self._upgrade_selected_tower()
            self.build_menu.handle_event(event)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_play_click(event.pos)

    # Xử lý khi người chơi click chuột: chọn tháp, xây tháp, nâng cấp
    def _handle_play_click(self, pos: tuple[int, int]) -> None:
        assert self.level and self.economy and self.build_menu

        # _upgrade_button_rect được _draw() tính lại mỗi frame; ở đây dùng giá trị của frame trước
        # để so khớp click, vì input luôn xử lý trước khi vẽ lại frame mới
        if self._upgrade_button_rect is not None and self._upgrade_button_rect.collidepoint(pos):
            self._upgrade_selected_tower()
            return

        # Bỏ qua click vào thanh xây dựng
        if pos[1] >= Settings.SCREEN_HEIGHT - 78:
            return

        # Click vào tower đã có → chọn (để upgrade/sell sau)
        for tower in self.towers:
            if tower.rect.collidepoint(pos):
                self.selected_tower = tower
                return

        slot = self.level.slot_at(pos)
        if slot is None or slot.occupied:
            self.selected_tower = None
            return

        tid = self.build_menu.selected_tower_id
        if tid is None:
            return
        cost = int(self.assets.towers[tid]["cost"])
        if not self.economy.try_spend(cost):
            return

        tower = Tower.create(tid, slot, self.assets.towers, self.assets)
        slot.occupied = True
        self.towers.add(tower)
        for s in tower.soldiers:
            self.soldiers.add(s)
        self.selected_tower = tower

    # Vẽ nút nâng cấp hiển thị phía trên tháp đang chọn
    def _draw_upgrade_button(self) -> pygame.Rect | None:
        tower = self.selected_tower
        if tower is None:
            return None
        assert self.economy is not None

        if tower.can_upgrade():
            cost = tower.upgrade_cost()
            label = f"Upgrade  ({cost}g)"
            affordable = self.economy.gold >= cost
            bg = (55, 130, 70) if affordable else (90, 55, 55)
        else:
            label = "MAX LEVEL"
            bg = (70, 70, 80)

        text = self.hud.small.render(label, True, Settings.WHITE)
        rect = pygame.Rect(0, 0, text.get_width() + 24, text.get_height() + 12)
        rect.midbottom = (int(tower.pos.x), tower.rect.top - 8)
        rect.clamp_ip(self.screen.get_rect())

        pygame.draw.rect(self.screen, bg, rect, border_radius=6)
        pygame.draw.rect(self.screen, (20, 20, 20), rect, 2, border_radius=6)
        self.screen.blit(text, (rect.x + 12, rect.y + 6))
        return rect

    # Kiểm tra tiền và thực hiện nâng cấp tháp đang chọn
    def _upgrade_selected_tower(self) -> None:
        assert self.economy is not None
        tower = self.selected_tower
        if tower is None or not tower.can_upgrade():
            return
        if not self.economy.try_spend(tower.upgrade_cost()):
            return
        tower.upgrade()

    # Cập nhật logic: di chuyển quái, tháp bắn, đạn bay, hiệu ứng
    def _update(self, dt: float) -> None:
        if self.state != GameState.PLAYING:
            return
        assert self.waves and self.economy

        self.waves.update(dt)

        # Quái
        for enemy in list(self.enemies):
            enemy.update(dt)
            if enemy.reach_end():
                # Lưu ý: enemy.kill() (pygame) chỉ gỡ sprite khỏi group, không set alive_flag=False
                # như kill_reward() — đạn đang bay tới quái đã thoát trước đó vẫn có thể tính là hạ gục
                enemy.kill()
                self._on_enemy_escaped()

        # Trụ và đạn
        for tower in self.towers:
            gold = tower.update(dt, self.enemies, self.projectiles, self.soldiers, self.effects)
            if gold:
                self.economy.add_gold(gold)
                self.economy.add_score(gold)

        for proj in list(self.projectiles):
            proj.update(dt, self.enemies)
            if proj.gold_earned:
                self.economy.add_gold(proj.gold_earned)
                self.economy.add_score(proj.gold_earned)

        self.effects.update(dt)

        if self.waves.state == WaveState.COMPLETE and len(self.enemies) == 0:
            self.state = GameState.WIN
            self._export_score()

    # Vẽ tất cả đối tượng (bản đồ, tháp, lính, quái, UI) lên màn hình
    def _draw(self) -> None:
        if self.state == GameState.MENU:
            self.main_menu.draw(self.screen)
            return

        assert self.level and self.economy and self.waves and self.build_menu
        self.level.draw(self.screen, self.assets, pygame.mouse.get_pos())

        if self.selected_tower is not None:
            self.selected_tower.draw_range(self.screen)

        self.towers.draw(self.screen)
        self.soldiers.draw(self.screen)
        self.enemies.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw_hp(self.screen)
        self.projectiles.draw(self.screen)
        self.effects.draw(self.screen)

        self._upgrade_button_rect = self._draw_upgrade_button()

        hint = ""
        if self.waves.state == WaveState.IDLE:
            hint = "Press SPACE to start the next wave"
        elif self.waves.state == WaveState.SPAWNING:
            hint = "Incoming!"

        if self.selected_tower is not None:
            tower = self.selected_tower
            name = tower.data.get("name", tower.tower_id)
            if tower.can_upgrade():
                hint = f"{name} Lv.{tower.level} — press U to upgrade ({tower.upgrade_cost()}g)"
            else:
                hint = f"{name} Lv.{tower.level} (MAX)"

        self.hud.draw(
            self.screen,
            lives=self.economy.lives,
            gold=self.economy.gold,
            wave_index=self.waves.display_wave,
            wave_total=self.waves.total_waves,
            hint=hint,
        )
        self.build_menu.draw(self.screen)

        if self.state == GameState.WIN:
            self.end_screen.draw(self.screen, True, self.economy.score, self.economy.gold)
        elif self.state == GameState.LOSE:
            self.end_screen.draw(self.screen, False, self.economy.score, self.economy.gold)

    # Ghi lại điểm số và kết quả Thắng/Thua ra tệp score.txt
    def _export_score(self) -> None:
        assert self.economy is not None
        result = "WIN" if self.state == GameState.WIN else "LOSE"
        line = f"{result} score={self.economy.score} gold={self.economy.gold} lives={self.economy.lives}\n"
        with self._score_path.open("a", encoding="utf-8") as f:
            f.write(line)

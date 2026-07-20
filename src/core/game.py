"""[Member A] Game coordinator: states, input routing, update/draw order."""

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


class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    WIN = auto()
    LOSE = auto()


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

        # Initialized in start_level()
        self.level: GameMap | None = None
        self.economy: Economy | None = None
        self.waves: WaveManager | None = None
        self.build_menu: BuildMenu | None = None

        self.enemies = pygame.sprite.Group()
        self.towers = pygame.sprite.Group()
        self.projectiles = pygame.sprite.Group()
        self.soldiers = pygame.sprite.Group()
        self.selected_tower: Tower | None = None

        self._score_path = Path(__file__).resolve().parents[2] / "score.txt"

    def start_level(self, map_id: str = Settings.DEFAULT_MAP) -> None:
        self.level = GameMap.load(map_id)
        self.economy = Economy(self.level.starting_gold, self.level.starting_lives)
        self.enemies.empty()
        self.towers.empty()
        self.projectiles.empty()
        self.soldiers.empty()
        self.selected_tower = None

        for slot in self.level.slots:
            slot.occupied = False
            slot.tower = None

        self.waves = WaveManager(
            enemy_data=self.assets.enemies,
            waypoints=self.level.get_waypoints(),
            enemy_group=self.enemies,
            assets=self.assets,
        )
        self.waves.on_enemy_escaped = self._on_enemy_escaped
        self.build_menu = BuildMenu(self.assets.towers)
        self.state = GameState.PLAYING

    def _on_enemy_escaped(self) -> None:
        assert self.economy is not None
        alive = self.economy.lose_life(1)
        if not alive:
            self.state = GameState.LOSE
            self._export_score()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(Settings.FPS) / 1000.0
            self._handle_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()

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

            # PLAYING
            assert self.build_menu is not None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = GameState.MENU
                    continue
                if event.key == pygame.K_SPACE:
                    self.waves.start_next_wave()
            self.build_menu.handle_event(event)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_play_click(event.pos)

    def _handle_play_click(self, pos: tuple[int, int]) -> None:
        assert self.level and self.economy and self.build_menu

        # Ignore clicks on build bar
        if pos[1] >= Settings.SCREEN_HEIGHT - 78:
            return

        # Click existing tower → select (upgrade/sell later)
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
        slot.tower = tower
        self.towers.add(tower)
        for s in tower.soldiers:
            self.soldiers.add(s)
        self.selected_tower = tower

    def _update(self, dt: float) -> None:
        if self.state != GameState.PLAYING:
            return
        assert self.waves and self.economy

        self.waves.update(dt)

        # Enemies
        for enemy in list(self.enemies):
            enemy.update(dt)
            if enemy.reach_end():
                enemy.kill()
                self._on_enemy_escaped()

        # Towers + projectiles
        for tower in self.towers:
            gold = tower.update(dt, self.enemies, self.projectiles, self.soldiers)
            if gold:
                self.economy.add_gold(gold)
                self.economy.add_score(gold)

        for proj in list(self.projectiles):
            proj.update(dt, self.enemies)
            if getattr(proj, "gold_earned", 0):
                self.economy.add_gold(proj.gold_earned)
                self.economy.add_score(proj.gold_earned)

        if self.waves.state == WaveState.COMPLETE and len(self.enemies) == 0:
            self.state = GameState.WIN
            self._export_score()

    def _draw(self) -> None:
        if self.state == GameState.MENU:
            self.main_menu.draw(self.screen)
            return

        assert self.level and self.economy and self.waves and self.build_menu
        self.level.draw(self.screen, self.assets)

        if self.selected_tower is not None:
            self.selected_tower.draw_range(self.screen)

        self.towers.draw(self.screen)
        self.soldiers.draw(self.screen)
        self.enemies.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw_hp(self.screen)
        self.projectiles.draw(self.screen)

        hint = ""
        if self.waves.state == WaveState.IDLE:
            hint = "Press SPACE to start the next wave"
        elif self.waves.state == WaveState.SPAWNING:
            hint = "Incoming!"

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

    def _export_score(self) -> None:
        assert self.economy is not None
        result = "WIN" if self.state == GameState.WIN else "LOSE"
        line = f"{result} score={self.economy.score} gold={self.economy.gold} lives={self.economy.lives}\n"
        with self._score_path.open("a", encoding="utf-8") as f:
            f.write(line)

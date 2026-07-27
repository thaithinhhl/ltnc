"""[Member A] Sinh quái theo đợt (wave) từ data/waves.json."""

from __future__ import annotations

import json
from enum import Enum, auto
from pathlib import Path
from typing import Callable

import pygame

from src.core.settings import DATA_DIR
from src.entities.enemy import Enemy


# Quản lý các trạng thái của đợt tấn công
class WaveState(Enum):
    IDLE = auto()          # đang chờ người chơi bắt đầu đợt tiếp theo
    SPAWNING = auto()
    IN_PROGRESS = auto()   # đã sinh hết quái, đang chờ dọn sạch
    COMPLETE = auto()      # đã xong tất cả các đợt


# Điều phối việc sinh ra quái vật theo lịch trình json
class WaveManager:
    def __init__(
        self,
        enemy_data: dict,
        waypoints: list[pygame.Vector2],
        enemy_group: pygame.sprite.Group,
        waves_path: Path | None = None,
        assets=None,
        effects_group=None,
    ) -> None:
        path = waves_path or (DATA_DIR / "waves.json")
        with path.open(encoding="utf-8") as f:
            raw = json.load(f)
        self.waves: list[dict] = raw["waves"]
        self.enemy_data = enemy_data
        self.waypoints = waypoints
        self.enemy_group = enemy_group
        self.assets = assets
        self.effects_group = effects_group

        self.wave_index = 0  # bắt đầu từ 0; hiển thị thì +1
        self.state = WaveState.IDLE
        self._queue: list[str] = []
        self._timer = 0.0
        self._delay = 0.7
        self.on_enemy_escaped: Callable[[], None] | None = None

    @property
    def total_waves(self) -> int:
        return len(self.waves)

    @property
    def display_wave(self) -> int:
        return min(self.wave_index + 1, self.total_waves)

    def can_start_wave(self) -> bool:
        return self.state == WaveState.IDLE and self.wave_index < self.total_waves

    # Khởi động đợt quái tiếp theo
    def start_next_wave(self) -> bool:
        if not self.can_start_wave():
            return False
        wave = self.waves[self.wave_index]
        self._delay = float(wave.get("delay_between", 0.7))
        self._queue = []
        for pack in wave["enemies"]:
            self._queue.extend([pack["type"]] * int(pack["count"]))
        self._timer = 0.0
        self.state = WaveState.SPAWNING
        return True

    # Bộ đếm giờ để liên tục sinh quái vật vào bản đồ
    def update(self, dt: float) -> None:
        if self.state == WaveState.SPAWNING:
            self._timer -= dt
            if self._timer <= 0 and self._queue:
                enemy_type = self._queue.pop(0)
                data = self.enemy_data[enemy_type]
                enemy = Enemy(enemy_type, data, self.waypoints, self.assets, self.effects_group)
                self.enemy_group.add(enemy)
                self._timer = self._delay
            if not self._queue:
                self.state = WaveState.IN_PROGRESS

        if self.state == WaveState.IN_PROGRESS and len(self.enemy_group) == 0:
            self.wave_index += 1
            if self.wave_index >= self.total_waves:
                self.state = WaveState.COMPLETE
            else:
                self.state = WaveState.IDLE

    def notify_escape(self) -> None:
        if self.on_enemy_escaped:
            self.on_enemy_escaped()

# Kingdom Defense — 2D Tower Defense (Pygame)

## I. Thông tin chung

| Mục | Nội dung |
| :--- | :--- |
| **Tên dự án** | Kingdom Defense |
| **Thể loại** | 2D Tower Defense (phong cách Kingdom Rush) |
| **Stack** | Python 3.10+ · Pygame |
| **Thời gian** | 14 ngày (MVP) |
| **Nhóm** | 3 thành viên |

Người chơi bảo vệ **Lõi** bằng cách xây tháp trên các **ô xây dựng (build slots)** dọc đường đi. Quái theo **waypoints**, sống sót đến cuối thì trừ máu người chơi. Mục tiêu: sống hết các wave.

---

## II. Gameplay (MVP)

### Core loop
1. **Chuẩn bị** — nhìn map, chọn loại tháp, click slot trống để xây (trừ vàng).
2. **Phòng thủ** — wave spawn, tháp tự khóa mục tiêu và bắn.
3. **Can thiệp** — nâng cấp / bán tháp; (tuỳ chọn) skill AoE.

### Nội dung MVP
| Hệ thống | Chi tiết |
| :--- | :--- |
| Map | 1 map: đường đất + waypoints + build slots + decor thật (cây/bụi/đá) |
| Tháp (4 loại) | **Archer** (bắn nhanh), **Mage** (sát thương cao), **Artillery** (AoE), **Barracks** (lính chặn đường) — building sprite thật (Tiny Swords, phe Blue) |
| Quái | Goblin (nhanh/yếu), Armored (giáp), Ogre (tank) — unit sprite thật (Tiny Swords, phe Red) |
| Tài nguyên | Vàng, mạng (lives), đếm wave |
| UI | HUD (lives / gold / wave), menu chọn tháp, win/lose |
| Win / Lose | Hết wave → thắng · Lives = 0 → thua |

### Ngoài MVP (nếu còn thời gian)
- Skill click-to-cast AoE
- Nhiều map
- Âm thanh, particle, “KBOOM!” text
- Nút Upgrade/Sell + animation Run/Attack thật cho unit (xem `FEATURES.md`)

---

## III. Kiến trúc kỹ thuật

```text
┌─────────────────────────────────────────────────────────┐
│  main.py          → khởi tạo, vòng lặp 60 FPS + dt      │
│  Game (core)      → State Machine + điều phối hệ thống   │
└─────────────┬───────────────────────────────────────────┘
              │
     ┌────────┼────────┬──────────────┐
     ▼        ▼        ▼              ▼
  Map/Path  Waves   Combat         UI/HUD
  Slots     Spawn   Targeting      Menus
            Gold    Projectiles    Build picker
            Lives   Barracks block
```

### Nguyên tắc thiết kế
1. **State Machine** — `MENU` → `PLAYING` → `WAVE_CLEAR` / `WIN` / `LOSE`
2. **Delta time (`dt`)** — mọi chuyển động/animation nhân `dt`, không phụ thuộc FPS máy
3. **Data-driven** — chỉ số tháp/quái/wave nằm trong `data/*.json`
4. **Sprite groups** — `enemies`, `towers`, `projectiles`, `soldiers` (Pygame `sprite.Group`)
5. **Targeting** — khoảng cách Euclid trong tầm; Barracks dùng lính đứng trên path để chặn
6. **Va chạm** — đạn vs quái: `colliderect` / khoảng cách; range tháp: circle check

---

## IV. Phân công 3 thành viên

Ownership rõ ràng theo **module**; giao diện giữa các phần là API công khai (class/method), không sửa lung tung file của người khác.

### Member A — Core & Map *(Owner: `src/core`, `data/maps`)*
| Trách nhiệm | File chính |
| :--- | :--- |
| Game loop, state machine, settings | `main.py`, `core/game.py`, `core/settings.py` |
| Map, waypoints, build slots | `core/map.py`, `data/maps/level_01.json` |
| Wave spawn, gold, lives, win/lose | `systems/wave_manager.py`, `systems/economy.py` |
| Điều phối update/draw | `core/game.py` |

**Deliverable ngày 7:** map chạy được, wave spawn theo path, trừ lives khi quái thoát.

### Member B — Entities & Combat *(Owner: `src/entities`, `src/systems/combat`)*
| Trách nhiệm | File chính |
| :--- | :--- |
| Enemy di chuyển theo waypoints + HP bar | `entities/enemy.py` |
| 4 loại tháp + nâng cấp cơ bản | `entities/tower.py` |
| Đạn / AoE | `entities/projectile.py` |
| Barracks soldiers chặn path | `entities/soldier.py` |
| Targeting & damage | `systems/combat.py` |

**Deliverable ngày 7:** archer + mage bắn chết quái; artillery AoE; barracks block cơ bản.

### Member C — UI, Data & Assets *(Owner: `src/ui`, `data/*.json`, `assets/`)*
| Trách nhiệm | File chính |
| :--- | :--- |
| HUD (heart / gold / wave) | `ui/hud.py` |
| Menu chính, build bar, win/lose | `ui/menu.py`, `ui/build_menu.py` |
| Load JSON + sprite thật (Tiny Swords) | `utils/assets.py`, `data/towers.json`, `data/enemies.json`, `data/waves.json`, `elements/` |
| (Tuỳ chọn) SFX / VFX text | `assets/sounds/`, `ui/fx.py` |

**Deliverable ngày 7:** HUD + chọn tháp + click slot để build; màn win/lose.

### Quy ước làm việc nhóm
- **Branch:** `feature/a-core`, `feature/b-combat`, `feature/c-ui`
- **Không** sửa file ngoài ownership trừ khi PR đã agree API
- **API ổn định sớm** (xem mục V) — viết stub trước, implement sau
- Mỗi ngày merge vào `main` khi build vẫn chạy (`python main.py`)

---

## V. API giao tiếp giữa members (ổn định sớm)

```python
# Member A cung cấp
map.get_waypoints() -> list[tuple[float, float]]
map.get_build_slots() -> list[BuildSlot]
map.draw(surface, assets=None)   # nền + path + decor thật + slots
economy.try_spend(cost) -> bool
economy.add_gold(amount)
economy.lose_life(n=1) -> bool   # True nếu còn sống
wave_manager.update(dt)          # spawn enemies vào group

# Member B cung cấp
Enemy(enemy_id, data, waypoints, assets=None)
Tower.create(tower_id, slot, tower_catalog, assets=None) -> Tower
tower.update(dt, enemies, projectile_group, soldier_group) -> int   # gold thu được
projectile.update(dt, enemies)

# Member C cung cấp
hud.draw(surface, lives, gold, wave_index, wave_total)
build_menu.selected_tower_id -> str | None
build_menu.handle_event(event)
assets.get_image(name) -> Surface                              # placeholder cũ (assets/sprites/)
assets.get_building(faction, building, max_size) -> Surface | None
assets.get_unit_frame(faction, unit, anim, size) -> Surface | None
assets.get_item(rel_path, max_size) -> Surface | None
assets.get_decoration(rel_path, size) -> Surface | None
```

---

## VI. Cấu trúc thư mục

```text
ltnc/
├── main.py                 # Entry point
├── requirements.txt
├── readme.md
├── FEATURES.md              # Roadmap tính năng ngắn gọn
├── data/
│   ├── towers.json         # 4 loại tháp + faction/building/soldier_unit
│   ├── enemies.json        # Goblin / Armored / Ogre + faction/unit
│   ├── waves.json          # Thành phần từng wave
│   └── maps/
│       └── level_01.json   # Waypoints + build slots
├── elements/                # Tiny Swords (Free Pack) — art gốc
│   ├── Buildings/           # 5 phe màu: Archery, Barracks, Castle, House, Monastery, Tower
│   ├── Units/                # Archer, Lancer, Monk, Pawn, Warrior (mỗi phe)
│   ├── Terrain/              # Tileset, Decorations (cây/bụi/đá), Resources
│   ├── UI Elements/
│   └── Particle FX/
├── assets/
│   ├── sprites/             # placeholder cũ / sprite tự thêm
│   ├── sounds/
│   └── maps/
└── src/
    ├── core/               # [A] engine, map, settings
    ├── entities/           # [B] enemy, tower, projectile, soldier
    ├── systems/            # [A/B] wave, economy, combat
    ├── ui/                 # [C] hud, menus
    └── utils/              # [C] assets, helpers
```

---

## VII. Giải thích chức năng từng file

### `main.py`
Điểm khởi chạy duy nhất: thêm thư mục gốc vào `sys.path`, `pygame.init()`, tạo cửa sổ theo `Settings`, dựng `Game` rồi gọi `game.run()`. Không chứa logic gameplay.

### `src/core/` — khung xương & điều phối *(Member A)*
| File | Chức năng |
| :--- | :--- |
| `settings.py` | Hằng số toàn cục (kích thước màn hình, FPS, bảng màu, đường dẫn thư mục). Mọi module khác import từ đây thay vì hard-code số. |
| `map.py` | Class `GameMap` — nạp waypoints/build slots từ `data/maps/*.json`, làm mượt đường đi (`_smooth_path`: giữ góc vuông, chỉ bo tròn nhẹ mỗi khúc cua), vẽ nền/đường/trang trí/ô đặt trụ. |
| `game.py` | Class `Game` — "nhạc trưởng": giữ state (`MENU/PLAYING/WIN/LOSE`), routing input chuột/phím, gọi update/draw của mọi hệ thống khác đúng thứ tự mỗi khung hình. |

### `src/entities/` — các thực thể sống trong scene *(Member B)*
| File | Chức năng |
| :--- | :--- |
| `enemy.py` | Class `Enemy` — quái đi theo waypoints, dừng lại nếu bị lính chặn (`blocked_by`), phát hiệu ứng khi chết. |
| `tower.py` | Class `Tower` — trụ tự tìm mục tiêu và bắn đạn; nếu là `barracks` thì sinh và quản lý lính (`Soldier`); có nâng cấp đổi skin theo cấp. |
| `soldier.py` | Class `Soldier` — lính từ doanh trại, ra chặn quái gần đường, cận chiến, hết máu thì chết và nhả mục tiêu. |
| `projectile.py` | Class `Projectile` — đạn bay từ trụ đến quái (tên/tia bắn một mục tiêu) hoặc bom (nổ diện rộng). |
| `effect.py` | Class `Effect` — hiệu ứng hạt chạy một lần (nổ/bụi/lửa), hết animation thì tự huỷ (`kill()`). |

### `src/systems/` — luật chơi thuần logic, không giữ đồ hoạ *(Member A/B)*
| File | Chức năng |
| :--- | :--- |
| `combat.py` | Hàm dùng chung: `find_target` (trụ tìm quái trong tầm, ưu tiên quái đi xa nhất trên path), `apply_damage`/`apply_aoe_damage` (trừ HP theo giáp, trả vàng khi hạ gục). |
| `economy.py` | Class `Economy` — quản lý vàng, điểm, mạng sống người chơi. |
| `wave_manager.py` | Class `WaveManager` — đọc `data/waves.json`, sinh quái theo hàng đợi + độ trễ, theo dõi state của từng đợt (`IDLE/SPAWNING/IN_PROGRESS/COMPLETE`). |

### `src/ui/` — giao diện vẽ lên màn hình *(Member C)*
| File | Chức năng |
| :--- | :--- |
| `hud.py` | Class `HUD` — bảng góc trên-trái hiển thị mạng/vàng/đợt quái. |
| `build_menu.py` | Class `BuildMenu` — thanh dưới cùng chọn loại trụ bằng phím `1`–`4` hoặc click. |
| `menu.py` | Màn hình menu chính và màn hình kết thúc (thắng/thua). |

### `src/utils/` — hạ tầng dùng chung *(Member C)*
| File | Chức năng |
| :--- | :--- |
| `assets.py` | Class `AssetStore` — nạp & cache ảnh/spritesheet từ `elements/`, cắt frame animation theo thời gian thực (`pygame.time.get_ticks()`); thiếu asset thì trả `None` để nơi gọi tự vẽ hình thay thế. |

### `data/` — cấu hình dạng dữ liệu, không phải code
Chỉ số tháp (`towers.json`), quái (`enemies.json`), kịch bản wave (`waves.json`), dữ liệu map (`maps/level_01.json`) — chỉnh cân bằng game ở đây, không cần sửa Python.

### Luồng phụ thuộc tổng quát
```text
main.py
  └─ Game (core/game.py)
       ├─ GameMap (core/map.py) ─ đọc data/maps/*.json
       ├─ WaveManager (systems/wave_manager.py) ─ đọc data/waves.json, sinh Enemy
       ├─ Tower / Soldier / Projectile / Effect (entities/*) ─ dùng systems/combat.py để tính sát thương
       ├─ Economy (systems/economy.py) ─ theo dõi vàng/mạng
       ├─ HUD / BuildMenu / MainMenu (ui/*)
       └─ AssetStore (utils/assets.py) ─ mọi entity/map dùng để lấy ảnh từ elements/
```

---

## VIII. Lịch 14 ngày (gợi ý)

| Ngày | A — Core | B — Combat | C — UI/Data |
| :---: | :--- | :--- | :--- |
| 1–2 | Scaffold, settings, state machine | Stub Enemy/Tower | JSON schema + placeholder sprites |
| 3–4 | Map + waypoints + slots | Di chuyển enemy + HP | HUD + build menu UI |
| 5–6 | Wave manager + economy | Archer/Mage + projectile | Click slot → build (gọi economy) |
| 7 | Checkpoint: demo playable | Artillery AoE | Win/Lose screens |
| 8–9 | Barracks slot & path block hook | Barracks soldiers | Polish HUD / chọn tháp |
| 10–11 | Win condition + balance waves | Upgrade / sell hooks | Sell/upgrade UI |
| 12–13 | Bugfix, 60 FPS | Balance damage/range | Art/SFX nhẹ |
| 14 | Demo + báo cáo | Demo + báo cáo | Demo + báo cáo |

---

## IX. Chạy dự án

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Điều khiển MVP
| Phím / chuột | Hành động |
| :--- | :--- |
| `1`–`4` | Chọn Archer / Mage / Artillery / Barracks |
| Click slot xanh | Xây tháp (nếu đủ vàng) |
| Click tháp | (sau) nâng cấp / bán |
| `SPACE` | Bắt đầu wave tiếp theo |
| `ESC` | Về menu |

---

## X. Use case matrix

| Chức năng | Actor | Logic |
| :--- | :--- | :--- |
| Build Tower | Player | Chọn loại → click slot trống → trừ vàng |
| Upgrade Tower | Player | Click tháp → trả vàng → tăng chỉ số |
| Sell Tower | Player | Gỡ tháp → hoàn một phần vàng |
| Spawn Wave | System | Đọc `waves.json`, spawn theo delay |
| Path Follow | System | Enemy nội suy giữa các waypoints |
| Target Search | Tower | Quét enemy trong range, khóa gần nhất / đầu path |
| Barracks Block | Soldier | Đứng trên path, kéo enemy vào melee |
| Export Score | System | Ghi điểm vào file khi win/lose |

---

## XI. Cẩm nang ôn tập báo cáo

> Mục **IV** ở trên là phân công cho **giai đoạn phát triển**, chia theo lớp kỹ thuật (core / entities / UI) nên khối lượng lệch nhau khá nhiều (712 / 658 / 346 dòng). Để **ôn tập trước khi báo cáo**, ba phần dưới đây chia lại theo khối lượng cân bằng hơn (549 / 601 / 595 dòng): chỉ hoán `combat.py` từ B sang A và `map.py` từ A sang C, các file còn lại giữ nguyên người phụ trách như mục IV.

### Luồng 1 khung hình (frame) đi qua cả 3 phần
1. **A** đọc input người chơi, cập nhật `WaveManager` (sinh quái nếu cần).
2. **B** — `Enemy`/`Tower`/`Soldier`/`Projectile` tự update, gọi `combat.py` (A) để tính sát thương.
3. **A** cộng vàng/điểm nhận được vào `Economy`.
4. **C** vẽ `GameMap`, A vẽ Tower/Enemy (B) đè lên, C vẽ HUD/BuildMenu cuối cùng.

### A — Vòng lặp & luật chơi (549 dòng, 6 file)

| File | Vai trò | Dòng |
| :--- | :--- | ---: |
| `main.py` | Điểm khởi chạy: init Pygame, tạo `Game`, chạy loop | 29 |
| `src/core/settings.py` | Hằng số cấu hình (màn hình, màu, font) | 32 |
| `src/core/game.py` | State machine, input, thứ tự update/draw mỗi frame | 304 |
| `src/systems/economy.py` | Vàng, mạng sống, điểm số | 31 |
| `src/systems/wave_manager.py` | Sinh quái theo đợt từ `waves.json` | 96 |
| `src/systems/combat.py` | Nhắm mục tiêu + công thức tính sát thương | 57 |

**Nhiệm vụ chính:** `Game` giữ máy trạng thái `MENU → PLAYING → WIN/LOSE` và vòng lặp `run()`: mỗi frame lấy `dt` (delta-time), xử lý input (click xây/chọn/nâng cấp tháp, phím `SPACE`/`U`/`ESC`), gọi update cho mọi nhóm đối tượng, vẽ lại toàn màn hình, rồi `flip()`. `WaveManager` đọc `data/waves.json`, xếp hàng đợi quái và tự chuyển qua 4 trạng thái `IDLE/SPAWNING/IN_PROGRESS/COMPLETE`. `Economy` chỉ giữ 3 số (vàng/mạng/điểm) qua các hàm cộng-trừ có kiểm tra. `combat.py` là 2 hàm dùng chung mà nhóm B gọi để tìm mục tiêu và trừ máu.

**Hàm/class cần nắm:**
- `Game.run()`, `Game._handle_events()`, `Game._update(dt)`, `Game._draw()`, enum `GameState`
- `WaveManager.start_next_wave()`, `WaveManager.update(dt)`, enum `WaveState`
- `Economy.try_spend()`, `add_gold()`, `lose_life()`, `add_score()`
- `combat.find_target()`, `combat.apply_damage()`, `combat.apply_aoe_damage()`

**Câu hỏi giảng viên có thể hỏi:**
1. Mỗi frame xử lý theo thứ tự nào? Vì sao phải theo đúng thứ tự đó (input trước, vẽ sau)?
2. `dt` (delta-time) dùng để làm gì? Nếu bỏ đi, game chạy trên máy nhanh/chậm khác nhau sẽ ra sao?
3. Vì sao `apply_damage()` luôn đảm bảo gây tối thiểu 1 sát thương dù giáp quái rất cao?
4. `WaveManager` chuyển sang `COMPLETE` khi nào? Vì sao đoạn đó dùng `if` độc lập chứ không phải `elif`?
5. Điều gì xảy ra khi người chơi hết mạng?
6. `find_target()` ưu tiên chọn quái nào trong tầm bắn? Vì sao chọn tiêu chí đó?

**Liên kết với phần khác:** Game gọi `Tower.update()` / `Enemy.update()` (B) mỗi frame rồi cộng vàng nhận về vào Economy; gọi `GameMap.draw()` và HUD/BuildMenu (C) để vẽ màn hình. WaveManager tạo ra các `Enemy` (B) từ dữ liệu JSON. `combat.py` được Tower/Soldier/Projectile (B) gọi trực tiếp — A cần hiểu nó đủ để giải thích cách B dùng.

### B — Đối tượng & chiến đấu (601 dòng, 5 file)

| File | Vai trò | Dòng |
| :--- | :--- | ---: |
| `src/entities/enemy.py` | Quái: di chuyển theo waypoints, tính `path_progress` | 123 |
| `src/entities/tower.py` | 4 loại trụ, bắn đạn hoặc sinh lính, nâng cấp | 191 |
| `src/entities/soldier.py` | Lính Barracks: chặn đường, cận chiến | 156 |
| `src/entities/projectile.py` | Đạn đơn mục tiêu / bom nổ lan (AoE) | 92 |
| `src/entities/effect.py` | Hiệu ứng hạt chạy 1 lần rồi tự biến mất | 39 |

**Nhiệm vụ chính:** `Enemy` đi theo `waypoints` của bản đồ và tự tính `path_progress` (để biết quái nào đi xa nhất). `Tower` có 4 loại (Archer/Mage/Artillery/Barracks) tạo qua factory method `create()`; tháp thường hết cooldown sẽ gọi `combat.find_target()` (A) rồi bắn ra một `Projectile` — riêng Barracks sinh 3 `Soldier` đứng chặn đường thay vì bắn xa. `Soldier` tự tìm quái gần nhất chưa bị chặn, chạy tới cận chiến và đánh dấu `blocked_by` lên quái đó để nó dừng lại. `Projectile` bay tới mục tiêu, khi va chạm gọi `apply_damage()`/`apply_aoe_damage()` (A), rồi lưu vàng kiếm được vào `gold_earned` để Game (A) đọc.

**Hàm/class cần nắm:**
- `Tower.create()`, `Tower.update(dt, …)`, `Tower.upgrade()`
- `Soldier.update(dt, …)`, `Soldier._acquire()`
- `Enemy.update(dt)`, `Enemy.kill_reward()`, `Enemy.reach_end()`
- `Projectile.update(dt, …)`, `Projectile._impact()`
- `Effect.update(dt)`

**Câu hỏi giảng viên có thể hỏi:**
1. Barracks khác các tháp còn lại ở điểm nào trong `update()`?
2. Vì sao `Tower.update()` của tháp bắn đạn luôn trả về 0, dù đạn có thể hạ gục quái và sinh vàng?
3. `blocked_by` dùng để làm gì? Nếu 2 Soldier cùng nhắm 1 Enemy thì sao?
4. Nâng cấp Tower thay đổi những chỉ số nào, theo hệ số bao nhiêu?
5. Vì sao đạn nổ lan (AoE) vẫn gây sát thương dù mục tiêu ban đầu đã chết trước khi đạn tới, còn đạn thường thì không bắn nếu mục tiêu đã chết?
6. `Effect` biết khi nào cần tự `kill()` bằng cách nào?

**Liên kết với phần khác:** `Enemy` được WaveManager (A) sinh ra từ `data/enemies.json`. Tower/Soldier/Projectile/Effect đều lấy hình ảnh qua `AssetStore` (C) và được vẽ theo thứ tự do `Game._draw()` (A) quyết định. Mọi phép tính sát thương/nhắm bắn đều gọi hàm ở `combat.py` (A) — không viết lại logic riêng trong nhóm B.

### C — Bản đồ & giao diện (595 dòng, 5 file)

| File | Vai trò | Dòng |
| :--- | :--- | ---: |
| `src/core/map.py` | Bản đồ, làm mượt đường đi, ô xây tháp, vignette | 249 |
| `src/ui/hud.py` | Thanh mạng / vàng / wave góc trên trái | 48 |
| `src/ui/menu.py` | Menu chính & màn hình thắng/thua | 87 |
| `src/ui/build_menu.py` | Thanh chọn tháp để xây phía dưới | 75 |
| `src/utils/assets.py` | Kho ảnh trung tâm, cắt sprite sheet, cache | 136 |

**Nhiệm vụ chính:** `GameMap.load()` đọc JSON bản đồ, làm mượt góc đường đi bằng nội suy bậc 2 (`_smooth_path`) để quái đi tự nhiên hơn, rồi tạo danh sách `BuildSlot`. `GameMap.draw()` vẽ theo lớp: nền ca-rô → đường đi 3 lớp màu → decor → ô xây tháp → lớp vignette làm tối 4 góc (được cache lại vì tính theo pixel tốn chi phí). `AssetStore` là kho ảnh trung tâm: `SpriteSheet` cắt 1 dải ảnh ngang thành nhiều khung vuông; các hàm `get_unit_frame`/`get_effect_frame`/`get_decoration` chọn khung theo thời gian thực, `get_building`/`get_item` lấy ảnh tĩnh đã scale — tất cả cache vào dict để không đọc lại ổ đĩa mỗi frame. HUD/MainMenu/EndScreen/BuildMenu chỉ nhận số liệu có sẵn (gold, lives, wave…) từ Game (A) rồi vẽ, không tự tính logic game.

**Hàm/class cần nắm:**
- `GameMap.load()`, `GameMap.draw()`, `_smooth_path()`, `_get_vignette()`, `_scatter_path_rocks()`
- `AssetStore.get_unit_frame()`, `get_sheet()`, `_scale_to_fit()`
- `HUD.draw()`
- `MainMenu.handle_event()`/`draw()`, `EndScreen.handle_event()`/`draw()`
- `BuildMenu.handle_event()`/`draw()`

**Câu hỏi giảng viên có thể hỏi:**
1. Vì sao cần làm mượt (bo tròn) góc đường đi thay vì để quái rẽ góc vuông?
2. Cache trong `AssetStore` lưu theo "key" như thế nào? Vì sao cần cache?
3. Vignette là gì, và vì sao lại cache theo kích thước màn hình thay vì tính lại mỗi frame?
4. `fps=0` trong `get_decoration`/`get_unit_frame` nghĩa là gì?
5. Vì sao `EndScreen` chấp nhận click ở bất kỳ đâu trên màn hình, còn `MainMenu` chỉ chấp nhận click đúng nút Play?
6. `BuildMenu` biết người chơi đang chọn tháp nào để xây bằng cách nào?

**Liên kết với phần khác:** `assets.py` là utility dùng chung: Map (C) dùng để vẽ decor, còn Enemy/Soldier/Tower/Effect (B) dùng để lấy animation. `GameMap` cung cấp waypoints + slots cho `Game.start_level()` (A) và WaveManager (A). HUD/BuildMenu chỉ hiển thị lại dữ liệu do Economy/WaveManager (A) và tháp đang chọn (B) cung cấp — không giữ logic riêng.

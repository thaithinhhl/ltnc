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

## VII. Lịch 14 ngày (gợi ý)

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

## VIII. Chạy dự án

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

## IX. Use case matrix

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

# Trình tự chi tiết: Vòng đời tải và sử dụng Assets từ A - Z

Tài liệu này sẽ bóc tách **từng bước một theo trình tự thời gian (Chronological Order)** từ lúc bạn nhấp chuột chạy file `main.py` cho tới khi quái và tháp thực sự hiển thị trên màn hình. Mọi dòng chảy hàm (Function Call) đều được truy vết.

---

## Bước 1: Khởi động Game (Entry Point)
File: `main.py`
1. Game chạy vào hàm `main()`.
2. Gọi `pygame.init()` để khởi động hệ thống đồ hoạ.
3. Tạo cửa sổ `screen = pygame.display.set_mode(...)`.
4. Kích hoạt cốt lõi game bằng cách gọi hàm: `game = Game(screen)`.

---

## Bước 2: Chuẩn bị Kho dữ liệu JSON & Bộ đệm Ảnh
File: `src/core/game.py` -> `src/utils/assets.py`
1. Bên trong hàm `Game.__init__(self, screen)`:
   - Dòng code đầu tiên đụng tới dữ liệu là: `self.assets = AssetStore()`.
2. Trong hàm `AssetStore.__init__(self)`:
   - Tạo hai cuốn từ điển (bộ nhớ đệm trên RAM) rỗng: `self._images = {}` và `self._sheets = {}`. Chúng đóng vai trò hứng ảnh để không phải đọc ổ cứng 2 lần.
   - Gọi hàm `load_json()` mở đọc file `data/towers.json`. Lấy toàn bộ chỉ số sát thương/giá tiền nạp vào RAM.
   - Gọi hàm `load_json()` mở đọc file `data/enemies.json`. Lấy toàn bộ tốc độ/máu nạp vào RAM.
   
*=> Kết quả:* Ngay giây đầu tiên mở game, chưa có bức ảnh nào được tải, nhưng mọi **con số lý thuyết** đã nằm sẵn trong bộ nhớ.

---

## Bước 3: Người chơi ấn "Play" -> Tải Bản đồ (Map)
File: `src/ui/menu.py` -> `src/core/game.py` -> `src/core/map.py`
1. Khi có sự kiện Click vào nút "Play", `MainMenu` báo hiệu `"start"`. Hàm `Game._handle_events` nghe thấy liền gọi `self.start_level(map_id="level_01")`.
2. Trong hàm `start_level`:
   - Lập tức gọi `GameMap.load("level_01")`.
3. Trong hàm `GameMap.load`:
   - Mở file `data/maps/level_01.json` và phân tích chuỗi JSON.
   - Chạy hàm `_smooth_path(...)` để uốn cong mảng toạ độ `waypoints` (thay vì đường gãy khúc Zích zắc, thuật toán nội suy đắp thêm 16 điểm toạ độ phụ vào mỗi khúc cua).
   - Nạp các ô `BuildSlot` (bệ xây tháp) với toạ độ tương ứng.
   - Trả về đối tượng Bản đồ (GameMap).
4. Khởi tạo `WaveManager` truyền `waypoints` (đường đi) và kho `assets` vào để hệ thống tạo đợt quái biết đường mà chạy.
5. Đổi trạng thái game thành `GameState.PLAYING`.

---

## Bước 4: Vòng lặp đếm ngược và Sinh Quái Vật (Enemy Spawning)
File: `src/core/game.py` -> `src/systems/wave_manager.py` -> `src/entities/enemy.py`
1. Chuyển sang vòng lặp `Game._update(dt)` (đang quay 60 lần/giây):
   - Hàm này liên tục gọi `self.waves.update(dt)` (bộ đếm thời gian của WaveManager).
2. Khi đếm ngược (`_timer`) chạm mốc 0:
   - `WaveManager` bốc 1 tên quái từ hàng đợi `_queue` (Ví dụ: `"goblin_scout"`).
   - Truy vấn thông số chỉ số: `data = self.enemy_data["goblin_scout"]` (dữ liệu này ở Bước 2).
   - Khởi tạo quái vật: Gọi `Enemy("goblin_scout", data, waypoints, assets...)`.
3. Trong hàm `Enemy.__init__`:
   - Gán máu = `data["hp"]`, Tốc độ = `data["speed"]`.
   - Lấy biến nhận diện hình ảnh `faction` (hệ phái) và `unit` (loại quân).
   - Gọi ngay hàm `self._current_sprite()` để load ảnh đầu tiên.
4. **Vòng lặp load ảnh sâu bên trong (`AssetStore.get_unit_frame`):**
   - Hàm `get_unit_frame()` nhận tên (vd: quái Goblin đang hành động Run).
   - Kêu gọi `get_sheet(đường_dẫn_tới_ảnh.png)`.
   - Nếu `_sheets` không có ảnh này, gọi lệnh `pygame.image.load()` để tải thẳng file PNG từ ổ đĩa C. Cắt nhỏ dải băng hoạt ảnh đó ra.
   - Tính toán biến `index` (tức là lấy khung hình số mấy) dựa theo thời gian thực tế `pygame.time.get_ticks()`.
   - Cắt khung hình theo `index` đó ra, zoom to nhỏ tuỳ ý, nhét vô từ điển `_images` rồi trả về cho quái vật `Enemy`.
*=> Kết quả:* Con quái ra đời, biết được vị trí của nó, có máu, có ảnh đồ hoạ.

---

## Bước 5: Người chơi Click xây Tháp (Tower Building)
File: `src/core/game.py` -> `src/entities/tower.py`
1. Người chơi trỏ chuột vào bệ đá trên bản đồ. Nhấn Click trái.
2. Hàm `Game._handle_play_click(pos)` kích hoạt:
   - Dò quét danh sách bệ đá xem chuột trúng ô nào (`self.level.slot_at(pos)`).
   - Kiểm tra ví tiền (`self.economy.try_spend(cost)`).
   - Tiền đủ! -> Đưa lệnh thi công `Tower.create(mã_tháp, slot, kho_towers, kho_assets)`.
3. Hàm `Tower.create`:
   - Bốc dữ liệu sát thương/tầm bắn của mã_tháp (vd `"archer"`) từ kho JSON ném cho Constructor của `Tower`.
4. Trong hàm `Tower.__init__`:
   - Gán Level của tháp là 1. Tương ứng với biến `faction` (Hệ phái) cấp thấp nhất mặc định là `"Black"`.
   - Kêu gọi hàm `_refresh_image()` -> gọi `_build_image()`
   - Dẫn vào hàm `AssetStore.get_building("Black", "Archer_Tower", ...)`
   - Giống hệt quái vật, `AssetStore` tải ảnh nhà cung màu đen từ ổ đĩa lên bộ nhớ `_images` và đắp lên màn hình.
5. (Riêng tháp Lính Barracks): Lệnh init tháp nảy sinh ra vòng lặp tạo 3 lính (`Soldier`). Lính cũng gọi ngược quy trình tải Spritesheet của quái vật (Bước 4) để bốc hoạt ảnh vung kiếm/chạy bộ của phe phe lính tương ứng.

---

## Bước 6: Liên tục Vẽ lên Màn Hình (Render Loop)
File: `src/core/game.py` -> `src/core/map.py` (Vẽ)
1. Ở nửa cuối của vòng lặp 60 FPS, hàm `Game._draw()` được gọi.
2. Nó lần lượt ra lệnh vẽ chồng các lớp lên nhau theo thứ tự Z-index từ dưới lên trên:
   - `level.draw()`: Tô màu xanh lá, dùng vòng lặp vãi các khối sỏi đá trang trí `AssetStore.get_decoration()` ra lề đường, đắp bệ móng. Cây cỏ đung đưa liên tục là do FPS khác 0, frame được `AssetStore` cắt luân phiên liên tục dựa trên hệ thời gian thực.
   - `towers.draw()`: In hình ảnh toà tháp Black/Blue/Yellow.
   - `soldiers.draw()` & `enemies.draw()`: In hình Lính và Quái. Vì `_update(dt)` trước đó đã sửa toạ độ `pos`, nên ảnh in ra ở vị trí mới sẽ tạo hiệu ứng "di chuyển" trước mắt người chơi.
   - `projectiles.draw()` & `effects.draw()`: Vẽ viên đạn và lửa/khói nổ trên cùng đè lên người quái.
   - Cuối cùng là UI/HUD máu, tiền.
3. Lệnh chốt chặn `pygame.display.flip()` úp toàn bộ bức tranh đã vẽ đè lên màn hình cho người chơi thấy. Kết thúc 1 vòng đời frame.

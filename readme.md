# BẢN ĐẶC TẢ DỰ ÁN (PROJECT SPECIFICATION)

## I. Thông tin chung
* **Tên dự án (Đề xuất):** Tensor Grid / Neo Matrix
* **Thể loại:** 2D Tower Defense / Action Strategy (Thủ thành trên ma trận lưới)
* **Nền tảng & Ngôn ngữ:** Cài đặt cục bộ (Local desktop application) bằng ngôn ngữ Python, sử dụng thư viện đồ họa Pygame.
* **Thời gian phát triển:** 14 Ngày (Mô hình MVP - Sản phẩm khả dụng tối thiểu)

---

## II. Mô tả Trải nghiệm (Gameplay Overview)

**1. Bối cảnh (Lore Concept)**
Người chơi vào vai một Chỉ huy Chiến lược, chịu trách nhiệm bảo vệ "Lõi Năng Lượng" (Core) – thành trì cuối cùng trên một bản đồ dạng ma trận 2D. Kẻ thù là những làn sóng quái vật liên tục tràn vào, di chuyển men theo lộ trình định sẵn (Waypoints) để phá hủy Lõi. Người chơi đóng vai trò là một "bộ não" điều phối toàn cục thông qua việc xây tháp và tung kỹ năng.

**2. Vòng lặp Trải nghiệm (The Core Gameplay Loop)**
* **Giai đoạn Chuẩn bị (Build Phase):** Thời gian tạm ngưng. Người chơi tính toán chiến thuật, dùng tài nguyên mua và đặt các Trụ phòng thủ (Towers) vào các ô trống hợp lệ trên lưới (Grid).
* **Giai đoạn Đổ bộ (Defend Phase):** Hàng loạt quái vật xuất hiện. Trụ phòng thủ kích hoạt thuật toán rà quét độc lập, tự động phát hiện kẻ thù lọt vào tầm bắn và khai hỏa.
* **Giai đoạn Xoay chuyển (Active Intervention):** Người chơi thao tác chuột chọn các "Kỹ năng đặc biệt" (Skills) trên thanh công cụ, click vào bất kỳ tọa độ điểm nóng nào trên bản đồ để dội sát thương diện rộng (AoE), dọn dẹp chiến trường.

---

## III. Kiến trúc Kỹ thuật (Technical Architecture)

Hệ thống giải quyết 5 yêu cầu kỹ thuật cốt lõi bằng các phương pháp sau:

1. **Vòng đời trò chơi (Game State Machine):** 
   Trải nghiệm được quản lý bằng bộ máy trạng thái chặt chẽ (`MENU`, `BUILD_PHASE`, `DEFEND_PHASE`). Kết hợp tính toán `Delta Time (dt)` để mọi hoạt ảnh và tốc độ game luôn đồng bộ ở mức 60 FPS bất chấp cấu hình máy.
2. **Kiến trúc Lưới & Va chạm (Grid & Collision):** 
   Bản đồ là một mảng 2D. Thuật toán chặn không cho xây tháp đè lên đường đi của quái. Hệ thống va chạm `AABB` tính toán liên tục để viên đạn biết chính xác khi chạm vào quái vật.
3. **Tối ưu Hàng loạt Thực thể (Sprite Sheets):** 
   Hàng chục quái vật xuất hiện cùng lúc không làm giật game nhờ kỹ thuật cắt Sprite Sheets từ một ảnh duy nhất bằng `pygame.Surface.subsurface`. Mỗi quái vật là một Object độc lập tự quản lý khung hình (Animation) theo thời gian thực.
4. **Bắt sự kiện Đa luồng (Event Handling):** 
   Game rẽ nhánh tinh tế giữa việc nhận diện cú click chuột để xây tháp (logic ma trận tĩnh) và cú click chuột để kích hoạt kỹ năng nổ diện rộng (logic tọa độ vector động).
5. **Dò mục tiêu (Targeting):** 
   Các tháp phòng thủ liên tục quét danh sách quái vật, sử dụng công thức tính khoảng cách vector Euclid để khóa mục tiêu gần nhất.

---

## IV. Ma trận Yêu cầu Chức năng (Use Case Matrix)

| Chức năng | Tác nhân | Mô tả hành động (Logic) |
| :--- | :--- | :--- |
| **Add** Tower | Người chơi | Click chuột vào ô lưới hợp lệ để đặt tháp phòng thủ mới. |
| **Edit** Tower | Người chơi | Click vào tháp đã có để nâng cấp chỉ số (tầm bắn, sát thương). |
| **Delete** Tower | Người chơi | Chọn tháp đang có và gỡ bỏ để thu hồi tài nguyên. |
| **Cast** Skill | Người chơi | Kích hoạt kỹ năng, click tọa độ để thả sát thương diện rộng. |
| **Spawn** Wave | Hệ thống | Khởi tạo đợt quái vật di chuyển theo hệ thống Waypoints định sẵn. |
| **Search** Target | Hệ thống (Tháp)| Thuật toán chạy ngầm liên tục để quét và khóa mục tiêu gần nhất. |
| **Export** Score | Hệ thống | Trích xuất, lưu trữ dữ liệu điểm số vào file khi kết thúc game.. |

---

## V. Cấu trúc Thư mục Dự án

```text
tensor_grid/
│
├── main.py           # File gốc, chứa vòng lặp game và State Machine
├── settings.py       # Chứa các hằng số (FPS, GRID_SIZE, COLORS...)
├── ui.py             # Class quản lý Menu, Nút bấm và thao tác Kỹ năng
│
├── assets/           # Chứa tài nguyên đồ họa và âm thanh
│   ├── sprites/      # Các dải ảnh Sprite Sheets
│   └── sounds/       # Nhạc nền và hiệu ứng âm thanh
│
└── entities/         # Các đối tượng kế thừa pygame.sprite.Sprite
    ├── enemy.py      # Xử lý Waypoints, Animation đi bộ
    ├── tower.py      # Xử lý logic dò mục tiêu, khoảng cách
    └── bullet.py     # Tính toán hướng bay, va chạm
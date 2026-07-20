# Kingdom Defense — Danh sách tính năng

## Đã có

- **Map**: 1 màn (waypoints + build slots), decor thật (cây/bụi/đá từ Tiny Swords)
- **4 loại tháp**: Archer (bắn nhanh), Mage (sát thương cao), Artillery (AoE), Barracks (lính chặn đường) — building sprite thật
- **3 loại quái**: Goblin, Armored, Ogre — đi theo path, có thanh HP, sprite unit thật
- **Kinh tế**: vàng, mạng, điểm; thắng khi hết wave, thua khi hết mạng
- **UI**: HUD (lives/gold/wave), menu chọn tháp, màn win/lose
- **Art**: sprite Tiny Swords cho tower/enemy/soldier, mũi tên xoay theo hướng bắn

## Nên làm thêm

### Gameplay
- Nút Upgrade / Sell cho tháp đang chọn (đã có `selected_tower`, chưa có UI thao tác)
- Skill chủ động click-to-cast (AoE, làm chậm, stun)
- Quái bay — không bị Barracks chặn, buộc phải có tháp tầm xa
- Thêm map / độ khó tăng dần

### Cân bằng tháp
- Nhánh nâng cấp riêng cho từng loại tháp (không chỉ +damage/+range đều)
- Combo hiệu ứng: Mage làm chậm → Artillery AoE dọn đàn

### UI/UX
- Preview tầm bắn khi rê chuột trước khi xây
- Nút tăng tốc (x1/x2) để bỏ qua thời gian chờ wave
- Hiển thị thông tin quái sắp tới (wave preview)

### Âm thanh & hiệu ứng
- SFX: bắn, trúng đòn, quái chết, click UI
- Particle có sẵn trong pack (Explosion, Fire, Dust, Water Splash) khi bắn trúng / quái chết
- Nhạc nền theo trạng thái (menu / chiến đấu / thắng-thua)
- Animation chuyển động thật (Run/Attack) cho enemy & soldier thay vì chỉ đứng yên (Idle)

### Hạ tầng
- Lưu leaderboard điểm cao (thay vì chỉ append vào `score.txt`)
- Settings menu (âm lượng, độ phân giải)
- Save/continue tiến trình giữa các phiên chơi

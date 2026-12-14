# Báo cáo cá nhân — Vũ Gia Khang (2A202604069)

## 1. Thông tin thành viên

- Họ tên: Vũ Gia Khang
- MSSV: 2A202604069
- Email: 26ai.khangvg@vinuni.edu.vn
- Bí danh & vai trò trong nhóm: `P3` — Trưởng nhật ký kiêm Điều phối (quản lý độc quyền `ket-qua/audit_log.csv` trong quỹ 30 lượt, kiểm chứng trực quan `sequence_03`, tổng hợp `group_report.md` và 5 slide `ket-qua/present.pdf`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ**: Đề xuất `moving_px: 6.0` (trên 11/12 luồng camera sạch, chênh lệch trung vị `moving - static` đều `<= 4.5 px`, riêng `sequence_03 cam05` vọt lên `6.3–13.8 px`, trung vị `9.7 px`) và `yaw_jump_deg: 120` (40/41 track có `max_yaw_jump_deg = 0.0 deg`, tách biệt hoàn toàn `sequence_03 track 2` bị lật hướng `180.0 deg`).
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao)**: Mở kiểm tra cờ `moving_only` trên `sequence_03`, `cam05` tại `frame 2` (`track 1` xe đỗ và `track 8` xe chạy) và mở thêm tại `frame 15` (`track 8`). Kết luận: **Cờ ĐÚNG** — xe đỗ `T1..T6` vẫn ôm khít thân xe (`~1.9 px`), còn xe chạy `T7, T8, T10` bị hộp trượt lệch hẳn khỏi xe (`12.5–118.5 px`), xác nhận lỗi lệch đồng bộ thời gian (`SNS`/`PRC`).
- **Một lần đổi ý khi thấy số liệu mới**: Khi chạy script, cờ `moving_only` trên `sequence_03 cam05` chỉ báo khoảng `frame 0..9` nên ban đầu mình tưởng lỗi đồng bộ của `cam05` tự hồi phục từ `frame 10`; nhưng khi chủ động dùng 1 lượt mở `frame 15 cam05` kiểm tra `track 8`, mình thấy hộp `T8` vẫn lệch cực xa (`118.5 px`, và từ `frame 16` vượt cổng `match_gate_px = 120 px` nên không ghép được cặp 2D). Nhờ đó nhóm đổi quyết định từ Rework `cam05 frame 0..9` sang **Rework đồng bộ `cam05` toàn đoạn `frame 0..19`**.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ**: Đối chiếu sự phụ thuộc vào vận tốc/khoảng cách trên cùng một camera: lỗi **Đồng bộ** làm xe đỗ đứng yên vẫn khớp (`~2 px`) còn xe chạy càng nhanh hoặc càng tiến gần camera thì độ lệch pixel càng tăng mạnh (như `track 8` trên `seq03 cam05` tăng từ `9.6 px` lên `118.5 px`), trái ngược với lỗi **Calibration** nơi xe đỗ cũng lệch ngang bằng xe chạy.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/` và `report/`:
  - Quản lý toàn bộ 19 dòng (`19 / 30` lượt, không vượt `3` lượt/track và `10` lượt/sequence) trong `ket-qua/audit_log.csv`, trực tiếp thực hiện các lượt `#7..#13` (dòng 8–14) trên `sequence_03`.
  - Bốn dòng cờ đã xác nhận (`moving_only` `cam05`, `yaw_flip` `track 2`, `implied_speed` `track 4` & `track 6`) trong `ket-qua/flags_03.csv`.
  - Biên soạn `report/team/group_report.md` và bộ 5 slide trình bày `ket-qua/present.pdf`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng nằm ở **đồng bộ thời gian (time synchronization)** giữa camera và LiDAR/nhãn 3D (tương tự `sequence_03 cam05`). Vì xe đỗ không dịch chuyển theo thời gian nên hình chiếu không bị ảnh hưởng bởi độ trễ `Δt`, còn xe chạy đã di chuyển quãng đường `v · Δt` gây lệch `10 px` dọc hướng chạy. Mã nguyên nhân gốc: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Vì trong thực tế kiểm định sản xuất, bộ quy tắc và ngưỡng QC phải được chốt cố định trước khi áp lên các lô hàng mới. Việc gắn tag `lock-d27` trước khi nhận `sequence_05` ngăn việc tinh chỉnh ngưỡng theo dữ liệu kiểm tra (chống overfitting / data leakage), giúp đánh giá khách quan xem ngưỡng của nhóm có bắt đúng lỗi thật và giữ ít cờ sai trên dữ liệu mới hay không.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là: (1) **Nhầm lẫn/đổi chéo mã định danh `track_id` (ID swap — `LBL`)** giữa hai xe cách nhau `~8 m` qua 1 nhịp frame `0.1 s` (giống `track 4 <-> track 6` `84 m/s` ở `sequence_03`); hoặc (2) **Đứt frame trong quá trình trích xuất dữ liệu (`PRC`) / gán hộp nhảy sai vị trí (`LBL`)**. Dùng **1 lượt mở ảnh** ở frame kế tiếp ngay tại mốc nhảy (`frame_to`): nếu thấy hộp mang `track_id` đó đang khớp trên thân một chiếc xe khác ở cách vị trí cũ `~8 m` (và xe cũ bị gán sang ID khác) thì là **ID swap (`LBL`)**; nếu toàn bộ bối cảnh trong ảnh thay đổi đột ngột thì là **mất frame (`PRC`)**.

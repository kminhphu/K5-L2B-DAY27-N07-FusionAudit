# Báo cáo cá nhân — Vũ Văn Thắng (2A202603239)

## 1. Thông tin thành viên

- Họ tên: Vũ Văn Thắng
- MSSV: 2A202603239
- Email: Thangvuvan1708@gmail.com
- Bí danh & vai trò trong nhóm: `P4` — Trưởng QC (kiểm chứng trực quan `sequence_04`, tổng hợp bảng đúng/sai `ket-qua/check_report.md`, lập Phiếu QC 6 `ket-qua/qc6.csv` và bảng phán quyết `ket-qua/decision.md`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ**: Đề xuất `no_support_frames: 3` kèm `min_points: 10` (vì toàn bộ 40/41 track xe thật trên `sequence_01..04` luôn chứa `>= 20` điểm LiDAR mỗi frame, riêng `sequence_04 track 90` rơi về `0` điểm LiDAR kéo dài suốt `8` frame liên tiếp từ `frame 4..11`) và giữ dải `car_size_range` chiều dài `[3.0, 6.0] m` (40/41 track có `l_mean` từ `4.21–4.90 m`, tách riêng `sequence_04 track 5` dài `9.50 m`).
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao)**: Mở kiểm tra cờ `size_plausible` ở `sequence_04`, `frame 0`, `track 5`, `cam01` (`l = 9.50 m, w = 1.77 m, h = 1.50 m`) và cờ `no_support` ở `sequence_04`, `frame 6`, `track 90`, `cam01`. Kết luận: **Cả 2 cờ đều ĐÚNG** — `track 5` trên ảnh và LiDAR thực chất là một chiếc xe con dài `~4.5 m` nhưng bị vẽ hộp kéo dài gấp đôi thành `9.50 m` (`LBL`), còn `track 90` là hộp ma lơ lửng giữa khoảng trống với `0` điểm LiDAR và không có xe trên ảnh (`MDL`/`LBL`).
- **Một lần đổi ý khi thấy số liệu mới**: Trước khi mở ảnh `sequence_04 track 5` (`l = 9.50 m`), nhóm từng nghi ngờ đây có thể là một chiếc xe buýt hoặc xe tải dài thật ngoài đời bị luật `car_size_range [3.0, 6.0]` bắt nhầm (cờ sai / False Positive); nhưng sau khi mở trực tiếp `frame 0` đối chiếu đám điểm LiDAR và ảnh `cam01`, thấy thân xe thật chỉ là xe con bình thường bị hộp cuboid vẽ dư chiều dài gấp đôi, nên nhóm đổi sang xác nhận **cờ ĐÚNG (`correct=yes`, Rework `LBL`)**.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ**: Lập bảng so sánh **trung vị độ lệch (px) của xe đỗ và xe chạy theo từng camera** (như mục 3 trong `check_report.md`): khi cả hai cột xe đỗ và xe chạy cùng vọt lên cao (ví dụ `18.7 px` và `20.5 px` ở `seq01 cam03 frame 8..19`) thì là **Calibration (`SNS`)**; khi cột xe đỗ giữ thấp `~2 px` mà chỉ cột xe chạy vọt cao (`12.5 px` ở `seq03 cam05`) thì là **Đồng bộ (`SNS`/`PRC`)**.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`:
  - Hai lượt kiểm chứng `#14` và `#15` trên `sequence_04` (dòng 15–16) trong `ket-qua/audit_log.csv` và hai dòng cờ trong `ket-qua/flags_04.csv`.
  - Bảng Precision `8/8` và bảng độ lệch trung vị xe đỗ / xe chạy theo camera trong `ket-qua/check_report.md`.
  - Toàn bộ 15 dòng `camera × sequence` trong `ket-qua/qc6.csv` và bảng quyết định theo đơn vị nhỏ nhất trong `ket-qua/decision.md`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian (time-sync)** giữa camera và LiDAR. Xe đỗ có vận tốc bằng 0 nên việc ảnh chụp sớm hay muộn hơn LiDAR vài phần mười giây không làm hộp chiếu lệch khỏi xe; ngược lại xe đang chạy đã dịch chuyển trong khoảng lệch thời gian đó khiến hộp chiếu lệch `10 px`. Mã nguyên nhân gốc: **`SNS`** (cảm biến) hoặc **`PRC`** (quy trình xử lý dữ liệu).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Khóa ngưỡng bằng tag `lock-d27` đảm bảo tính khách quan của quy trình kiểm định độc lập: bộ ngưỡng được thiết kế từ `sequence_01..04` phải chứng minh được hiệu quả trên một lô dữ liệu hoàn toàn mới (`sequence_05`) mà không có sự can thiệp hậu kiểm (chống overfitting và data leakage).
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là: (1) **Lỗi hoán đổi `track_id` (ID swap — `LBL`)** giữa hai xe cách nhau khoảng `8 m` ở hai frame kế tiếp (`Δt = 0.1 s`); hoặc (2) **Lỗi mất/bỏ sót frame trung gian dẫn tới khoảng cách nhảy xa nhưng timestamp không cập nhật đúng (`PRC`), hoặc người gán nhãn đặt nhầm hộp sang vị trí trống (`LBL`)**. Dùng **1 lượt mở ảnh** tại frame sau bước nhảy (`frame_to`): nếu hộp của `track_id` này đang ôm vừa một chiếc xe khác gần đó và chiếc xe ban đầu bị mang một ID khác thì là **ID swap (`LBL`)**; nếu hộp rơi vào vùng trống không có xe thì là vẽ nhầm hộp, còn nếu mọi vật thể động trong khung hình đều nhảy xa đồng loạt thì là **mất frame (`PRC`)**.

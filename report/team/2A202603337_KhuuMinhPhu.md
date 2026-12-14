# Báo cáo cá nhân — Khưu Minh Phú (2A202603337)

## 1. Thông tin thành viên

- Họ tên: Khưu Minh Phú
- MSSV: 2A202603337
- Email: phukhuu39@gmail.com
- Bí danh & vai trò trong nhóm: `P1` — Trưởng guideline (phân tích phân bố `track_health_01..04.csv`, chốt ngưỡng `ket-qua/thresholds.yaml`, kiểm chứng trực quan `sequence_01`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ**: Đề xuất `size_cv: 0.05` (vì trên 41 track của `sequence_01..04`, có 38/41 track đạt `size_cv = 0.0` và 2 track ở `sequence_03` đạt `0.021`, tách hẳn 1 track lỗi ở `sequence_01` là `track 3` có `size_cv = 0.1111`), cùng `moving_speed_ms: 1.0` (tách 25 track xe đỗ `0.00–0.75 m/s` khỏi 16 track xe chạy `6.77–13.36 m/s`).
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao)**: Mở kiểm tra cờ `calib_step` trên `sequence_01`, `cam03`, tại `frame 7` và `frame 10` (đối chiếu `track 1` xe đỗ và `track 7` xe chạy). Kết luận: **Cờ ĐÚNG**, vì ở `frame 7` các hộp ôm khít xe (`1.4–2.9 px`), nhưng sang `frame 10` cả xe đỗ (`18.7 px`) lẫn xe chạy (`20.5 px`) đều bị dời ngang cùng biên độ `~1.10 deg` (`~19 px`), chứng tỏ lỗi xoay giá đặt `cam03` từ `frame 8` (`SNS`).
- **Một lần đổi ý khi thấy số liệu mới**: Ban đầu tại `frame 0` của `sequence_01` (bài T1), nhìn thấy cả 3 camera đều khớp (`0.3–3.4 px`) nên tưởng `sequence_01` có calibration tốt suốt chuỗi; nhưng khi đọc chuỗi độ lệch theo từng frame của `cam03` thấy bước nhảy bậc thang từ `frame 8..19` lên `1.10 deg` nên đổi sang kết luận `cam03` bị trôi/xoay calibration giữa chừng từ `frame 8`.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ**: So sánh độ lệch hình chiếu giữa **nhóm xe đỗ** và **nhóm xe chạy** trên cùng một camera trong cùng khoảng frame — nếu cả xe đỗ và xe chạy đều lệch xấp xỉ nhau thì chắc chắn là **Calibration**, còn nếu xe đỗ khớp mà chỉ xe chạy lệch tăng theo tốc độ thì là **Đồng bộ thời gian**.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`:
  - Toàn bộ 6 ngưỡng và `# lý do:` trong `ket-qua/thresholds.yaml` (khóa tại tag `lock-d27`).
  - Các dòng nhật ký lượt mở `#1..#5` (người duyệt `P1`, dòng 2–6) trong `ket-qua/audit_log.csv`.
  - Hai dòng cờ đã xác nhận (`calib_step` `cam03` `frame 8..19` và `size_drift` `track 3` `frame 10..19`) trong `ket-qua/flags_01.csv`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian (time-sync offset)** giữa luồng ảnh camera và LiDAR/nhãn 3D. Do xe đỗ đứng yên (`v ≈ 0`) nên lệch thời gian `Δt` không làm đổi vị trí trên ảnh (vẫn khớp), trong khi xe đang chạy di chuyển thêm `Δs = v · Δt` trong khoảng trễ đó làm hộp chiếu trượt khỏi thân xe `10 px`. Mã nguyên nhân gốc là **`SNS`** (đồng bộ phần cứng cảm biến) hoặc **`PRC`** (quy trình gán/ghép timestamp).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Phải khóa ngưỡng (tag `lock-d27`) trước khi xem `sequence_05` để tránh **overfitting (khớp quá mức)** bộ ngưỡng vào tập thực hành `sequence_01..04` và ngăn rò rỉ dữ liệu kiểm tra (data leakage). Nhờ chạy một lần duy nhất với ngưỡng đã khóa trên tập hold-out chưa từng thấy, nhóm mới đo được trung thực khả năng tổng quát hóa của bộ auto-QC khi đưa vào vận hành thực tế.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân khả dĩ là: (1) **Hoán đổi nhầm `track_id` (ID swap — `LBL`)** giữa hai chiếc xe cách nhau khoảng `8 m` trong `Δt = 0.1 s` (`8 / 0.1 = 80 m/s`); hoặc (2) **Rớt/mất nhiều frame liên tiếp mà timestamp ghi sai hoặc hộp bị vẽ nhảy ra vị trí trống (`PRC` / `LBL`)**. Cách dùng **1 lượt mở ảnh** để phân biệt: mở ngay frame sau bước nhảy (`frame_to` của cờ) trên camera nhìn rõ khu vực đó — nếu thấy `track_id` này đang ôm khít một chiếc xe thứ hai còn chiếc xe gốc ở vị trí cũ bị đổi sang một `track_id` khác thì xác nhận là **ID swap (`LBL`)**; còn nếu toàn cảnh đường phố và mọi xe khác đều nhảy vọt quãng xa bất thường thì là **rớt frame/lỗi timestamp (`PRC`)**.

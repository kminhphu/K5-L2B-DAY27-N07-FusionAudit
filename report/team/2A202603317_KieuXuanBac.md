# Báo cáo cá nhân — Kiều Xuân Bắc (2A202603317)

## 1. Thông tin thành viên

- Họ tên: Kiều Xuân Bắc
- MSSV: 2A202603317
- Email: kieubac2006@gmail.com
- Bí danh & vai trò trong nhóm: `P2` — Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, quản lý `flags_01..04.csv`, chạy một lần `flags_holdout.csv` trên `sequence_05` và kiểm chứng `sequence_02` + `sequence_05`)

## 2. Phần việc phụ trách và đóng góp cụ thể

- **Ngưỡng đã đề xuất và con số làm căn cứ**: Đề xuất `v_max_car_ms: 50` (vì toàn bộ 39/41 track xe bình thường ở `sequence_01..04` chỉ có vận tốc tức thời tối đa `14.1 m/s`, trong khi cặp lỗi nhảy vị trí vọt lên `84.5 m/s` — đặt `50 m/s` tạo biên an toàn rộng và bắt gọn cặp `95 m/s`, `91 m/s` trên `sequence_05`) và `calib_min_frames: 3` (để loại nhiễu đơn lẻ 1 frame `4.5 px` ở `sequence_02 frame 1`).
- **Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao)**: Mở xác nhận cờ `calib_step` trên tập hold-out `sequence_05`, `cam01` (`frame 12..19`, `0.75 deg`) tại `frame 11` và `frame 13` (gắn `track 1`), cùng cặp cờ `implied_speed` `track 3` & `track 8` tại `frame 14` và `frame 15` trên `cam03`. Kết luận: **Cả 3 cờ đều ĐÚNG** — ở `frame 13` mọi hộp xe đỗ (`13.4 px`) và xe chạy (`12.4 px`) trên `cam01` đều bị lệch ngang, còn ở `frame 15` hai xe `T3` và `T8` bị tráo `track_id` cho nhau.
- **Một lần đổi ý khi thấy số liệu mới**: Ban đầu khi thấy `sequence_02` ra `0 cờ`, mình lo bộ ngưỡng đang đặt quá lỏng làm lọt lỗi; nhưng khi kiểm tra chi tiết số đo của `sequence_02` (`max_deg <= 0.24 deg`, `size_cv = 0.0`, chỉ có nhiễu 1 frame `4.5 px` ở `frame 1 cam03`) và mở trực tiếp `frame 1 cam03` thấy hộp ôm khít thân xe, mình đổi ý khẳng định `sequence_02` thực sự là **sequence sạch** và ngưỡng `moving_px: 6.0, calib_min_frames: 3` đã lọc nhiễu rất chuẩn.
- **Dấu hiệu tin nhất để phân biệt calibration và đồng bộ**: Nhìn vào **độ lệch hình chiếu của xe đỗ (`speed_ms <= 1.0 m/s`)**: xe đỗ đứng yên trong thế giới thực nên hoàn toàn miễn nhiễm với độ trễ thời gian; hễ xe đỗ cũng bị lệch hộp khỏi thân xe cùng chiều với xe chạy (như `13.4 px` trên `seq05 cam01 frame 12..19`) thì chắc chắn là lỗi **Calibration (`SNS`)**.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`:
  - Sinh 4 bảng `ket-qua/track_health_01..04.csv`, cập nhật cột `checked/correct` cho `ket-qua/flags_01..04.csv`, và chạy đúng 1 lần `ket-qua/flags_holdout.csv` sau tag `lock-d27`.
  - Phụ trách lượt kiểm mẫu `#6` trên `sequence_02` (dòng 7) và 4 lượt xác nhận hold-out `#16..#19` trên `sequence_05` (dòng 17–20) trong `ket-qua/audit_log.csv`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Đây là chữ ký đặc trưng của **lỗi lệch đồng bộ thời gian (time-sync)** giữa thời điểm chụp ảnh camera và thời điểm quét LiDAR/nhãn 3D. Xe đỗ không di chuyển nên dù lệch thời gian hình chiếu vẫn nằm đúng chỗ, còn xe chạy đã tiến/lùi một đoạn tỷ lệ với vận tốc làm hình chiếu lệch `10 px`. Mã nguyên nhân gốc: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Khóa ngưỡng trước khi chạy `sequence_05` giúp `sequence_05` đóng vai trò tập **hold-out kiểm định độc lập**, chứng minh bộ ngưỡng không bị tinh chỉnh theo kiểu "nhìn đáp án rồi sửa luật" (overfitting). Nếu sửa ngưỡng sau khi thấy cờ của `sequence_05`, độ chính xác báo cáo sẽ bị thiên lệch và không còn đáng tin cậy cho các lô dữ liệu tiếp theo.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là: (1) **ID swap (`LBL`)** — nhãn `track_id` của xe này bị gán nhầm sang một xe khác cách đó `~8 m` ở frame kế tiếp (`0.1 s`); hoặc (2) **Hộp cuboid bị vẽ sai/nhảy ra khoảng trống hoặc chuỗi dữ liệu bị mất frame nhưng ghi sai delta timestamp (`LBL` / `PRC`)**. Chỉ cần **1 lượt mở ảnh** tại frame sau bước nhảy (`frame_to`): nếu thấy hộp của `track_id` đó nhảy sang ôm khít một chiếc xe khác ở gần đó (trong khi chiếc xe cũ mang ID mới) thì là **ID swap**; còn nếu hộp nằm chơ vơ giữa đường không khớp xe nào hoặc toàn cảnh ảnh nhảy cóc thì là lỗi vẽ hộp / rớt frame.

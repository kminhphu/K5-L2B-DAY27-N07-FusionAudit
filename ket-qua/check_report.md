# Bảng đúng/sai của bộ kiểm tra · Day 27

## 1. Bảng xác nhận cờ và Precision trên `sequence_01..04`

Quỹ lượt mở ảnh đã dùng ở chặng T3: **15 / 30 lượt** (còn dư 15 lượt cho `sequence_05`). Toàn bộ **8/8 cờ** sinh ra từ 6 luật đều đã được mở kiểm tra trực quan (`checked=yes`).

| Luật (`rule`) | Sequence | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) | Ghi chú phát hiện khi mở kiểm tra |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `calib_step` | `sequence_01` | 1 | 1 | 1 | 0 | 1/1 | `cam03` frame `8..19` (`1.10 deg`): cả xe đỗ (`18.7 px`) và xe chạy (`20.5 px`) đều lệch ngang nhảy bậc từ frame 8 (`SNS`) |
| `moving_only` | `sequence_03` | 1 | 1 | 1 | 0 | 1/1 | `cam05` báo cờ frame `0..9` (`9.7 px`); mở frame 15 thấy `track 8` vẫn lệch `118.5 px` (vượt `match_gate_px=120` từ frame 16), tức lỗi đồng bộ kéo dài toàn sequence `0..19` (`SNS`/`PRC`) |
| `size_plausible` | `sequence_04` | 1 | 1 | 1 | 0 | 1/1 | `track 5` frame `0..19` (`l=9.50 m`): xe con thật chỉ dài `~4.5 m` nhưng hộp 3D bị vẽ kéo dài dư gấp đôi (`LBL`) |
| `size_drift` | `sequence_01` | 1 | 1 | 1 | 0 | 1/1 | `track 3` frame `10..19` (`+25%`): từ frame 10 hộp 3D phình dài hơn cụm điểm LiDAR thật của xe (`LBL`) |
| `yaw_flip` *(từ `size_drift`)* | `sequence_03` | 1 | 1 | 1 | 0 | 1/1 | `track 2` frame `6..9`: từ frame 6 mũi hướng (heading) hộp 3D bị lật ngược `180°` (`LBL`) |
| `implied_speed` | `sequence_03` | 2 | 2 | 2 | 0 | 2/2 | `track 4` và `track 6` frame `11..12` (`84 m/s`): hai xe đỗ bị hoán đổi chéo `track_id` cho nhau từ frame 12 (`LBL`) |
| `no_support` | `sequence_04` | 1 | 1 | 1 | 0 | 1/1 | `track 90` frame `4..11` (`0` điểm LiDAR): hộp ma xuất hiện ở khoảng trống không có điểm LiDAR và không có xe trên ảnh (`MDL`/`LBL`) |
| **Tổng cộng** | `sequence_01..04` | **8** | **8** | **8** | **0** | **8/8** | `sequence_02` có **0 cờ** (đã kiểm mẫu xác nhận sạch) |

---

## 2. Nhận xét về Sequence sạch (`sequence_02`) và điều chỉnh ngưỡng

- **Sequence sạch**: `sequence_02` trả về **0 cờ** trên cả 6 luật.
- **Đánh giá ngưỡng có quá lỏng không & điều chỉnh vì sequence sạch**:
  - Trên `sequence_02`, toàn bộ 10 track có `size_cv = 0.0`, `max_yaw_jump_deg = 0.0°`, chiều dài `l_mean` từ `4.21–4.63 m`, tốc độ tức thời tối đa `13.6 m/s`, số điểm LiDAR mọi frame `>= 20`, góc lệch trung vị trên cả 3 camera chỉ `<= 0.24 deg` (`< 0.5 deg`).
  - Riêng tại **frame 1** của `sequence_02`, độ chênh `moving - static` có nhiễu ngắn hạn đơn lẻ đạt `4.5 px` trên `cam03` và `4.3 px` trên `cam05` trong đúng 1 frame. Nhóm giữ `moving_px: 6.0` và `calib_min_frames: 3` giúp lọc sạch nhiễu đơn lẻ này (0 cờ giả trên `sequence_02`, đã mở kiểm mẫu frame 1 `cam03` xác nhận hộp ôm khít xe), trong khi vẫn bắt nhạy các lỗi thật ở `sequence_01`, `sequence_03`, `sequence_04`. Ngưỡng hiện tại **vừa khít, không quá lỏng**.

---

## 3. Phân biệt Đồng bộ thời gian (Time-sync) và Calibration bằng bảng độ lệch trung vị xe đỗ / xe chạy

| Sequence | Camera | Trung vị xe đỗ (`speed <= 1.0 m/s`) | Trung vị xe chạy (`speed > 1.0 m/s`) | Chẩn đoán chữ ký |
| --- | :---: | ---: | ---: | --- |
| `sequence_01` | `cam01` | `2.4 px` | `2.0 px` | Khớp bình thường |
| `sequence_01` | `cam03` *(frame `0..7`)* | `1.4 px` | `2.9 px` | Khớp bình thường trước frame 8 |
| `sequence_01` | **`cam03` *(frame `8..19`)*** | **`18.7 px`** | **`20.5 px`** | **Lệch Calibration (`SNS`)**: nhảy bậc từ frame 8 (`1.10 deg` ≈ `19.2 px` với `fx=1000 px`), xe đỗ và xe chạy lệch ngang như nhau |
| `sequence_01` | `cam05` | `2.4 px` | `2.2 px` | Khớp bình thường |
| `sequence_02` | `cam01` / `cam03` / `cam05` | `1.7 / 1.6 / 2.1 px` | `2.3 / 3.1 / 2.5 px` | Sạch trên cả 3 camera |
| `sequence_03` | `cam01` / `cam03` | `2.2 / 2.1 px` | `1.7 / 2.2 px` | Khớp bình thường |
| `sequence_03` | **`cam05` *(frame `0..9` / `0..19`)*** | **`1.9 px` (`2.1 px`)** | **`12.5 px` (`9.6 px`)** | **Lệch Đồng bộ (`SNS`/`PRC`)**: xe đỗ vẫn khớp (`~2 px`), chỉ xe chạy lệch lớn (xe gần `track 8` lệch tới `118.5 px` ở frame 15) |
| `sequence_04` | `cam01` / `cam03` / `cam05` | `2.6 / 1.8 / 3.1 px` | `2.1 / 2.9 / 2.3 px` | Khớp bình thường (riêng `track 5` lệch tâm do hộp vẽ dư chiều dài `9.5 m`) |

**Tóm tắt đối chiếu trực tiếp**:
- **Calibration (`sequence_01`, `cam03`, frame `8..19`)**: Xe đỗ (`track 1..6`) lệch trung vị **`18.7 px`**, xe chạy (`track 7..10`) lệch trung vị **`20.5 px`** — không phụ thuộc vận tốc, khớp với góc xoay camera `1.10°` (`1000 · tan 1.10° ≈ 19.2 px`).
- **Đồng bộ thời gian (`sequence_03`, `cam05`, frame `0..19`)**: Xe đỗ (`track 1..6`) chỉ lệch **`1.9–2.1 px`** (ôm khít xe), trong khi xe chạy (`track 7..10`) lệch trung vị **`12.5 px`** ở frame `0..9` (riêng `track 8` lệch tăng dần từ `9.6 px` lên `118.5 px` ở frame 15 khi tiến gần camera).

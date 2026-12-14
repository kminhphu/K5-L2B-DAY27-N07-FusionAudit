# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: **N07** (Lớp **L2B**)
- Repo bài nộp: `K5-L2B-DAY27-N07-FusionAudit`
- Nhánh thực hiện: **A** (kèm bảng phân tích độ lệch trung vị xe đỗ / xe chạy theo từng camera của nhánh B)
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)
  1. **Khưu Minh Phú** (`2A202603337`) — `P1` · Trưởng guideline
  2. **Kiều Xuân Bắc** (`2A202603317`) — `P2` · Người chạy lệnh
  3. **Vũ Gia Khang** (`2A202604069`) — `P3` · Trưởng nhật ký kiêm Điều phối
  4. **Vũ Văn Thắng** (`2A202603239`) — `P4` · Trưởng QC

## 2. Tóm tắt ngưỡng và kết quả kiểm định (`sequence_01..04`)

- **Bảng ngưỡng đã khóa tại tag `lock-d27`**: xem `ket-qua/thresholds.yaml`.
  - Giữ nguyên tiêu chí lô `calib_deg: 0.5` (`~8.7 px` ở tâm ảnh với `fx = 1000 px`).
  - Các ngưỡng chọn từ điểm gãy phân bố 41 track: `calib_min_frames: 3`, `moving_px: 6.0`, `moving_speed_ms: 1.0`, `size_cv: 0.05`, `yaw_jump_deg: 120`, `v_max_car_ms: 50`, `no_support_frames: 3`.
- **Bảng đúng/sai bộ kiểm tra và tách Calibration vs Đồng bộ**: xem `ket-qua/check_report.md`.
  - Tổng cờ trên `sequence_01..04`: **8 cờ**, đã mở xem **8/8 cờ**, Precision đạt **`8/8`** (`sequence_02` là sequence sạch **0 cờ**, đã mở kiểm mẫu tại `frame 1 cam03` nơi nhiễu đơn lẻ đạt `4.5 px` để xác nhận sạch thật).
  - **Tách Calibration vs Đồng bộ**:
    - `sequence_01 cam03` (`frame 8..19`): xe đỗ lệch **`18.7 px`**, xe chạy lệch **`20.5 px`** (`1.10 deg`) → **Lệch Calibration (`SNS`)**.
    - `sequence_03 cam05` (`frame 0..19`): xe đỗ khớp **`1.9–2.1 px`**, xe chạy lệch trung vị **`12.5 px`** ở `frame 0..9` và xe gần `track 8` lệch tới **`118.5 px`** ở `frame 15` → **Lệch Đồng bộ thời gian (`SNS`/`PRC`)**.
- **Quỹ lượt mở ảnh đã dùng**: **`19 / 30` lượt** (`15` lượt ở T3 cho `sequence_01..04` + `4` lượt ở T4 cho `sequence_05`; chi tiết trong `ket-qua/audit_log.csv`).

## 3. Kết quả sequence kiểm tra (`sequence_05` Hold-out)

Chạy đúng **1 lần** sau khi gắn và đẩy tag `lock-d27` ra `ket-qua/flags_holdout.csv`, phát hiện **3 cờ** (đã mở 4 lượt ảnh xác nhận cả **3/3 cờ đúng**, **0 cờ sai**):

1. **`calib_step` tại `cam01`, `frame 12..19` (`0.75 deg`)**: Trước frame 12 xe đỗ và xe chạy khớp (`2.3 px` và `2.1 px`); từ `frame 12..19` cả xe đỗ (`13.4 px`) và xe chạy (`12.4 px`) đều nhảy bậc lệch ngang → **Lỗi Calibration `cam01` từ frame 12 (`SNS`)**. Hai camera `cam03` (`2.3–2.6 px`) và `cam05` (`2.1–2.2 px`) hoàn toàn sạch.
2. **`implied_speed` tại `track 3` (`95 m/s`) và `track 8` (`91 m/s`), `frame 14..15`**: Xác nhận trực quan giữa frame 14 và frame 15 hai xe `T3` (xe đỗ) và `T8` (xe chạy) bị hoán đổi chéo `track_id` cho nhau → **Lỗi ID swap (`LBL`)**.

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết đầy đủ 15 dòng `camera × sequence` trong `ket-qua/qc6.csv` và bảng đơn vị nhỏ nhất trong `ket-qua/decision.md`):

- **`Release` ngay toàn bộ**: `sequence_02` (cả 3 camera và 10 track suốt `frame 0..19`).
- **`Rework` đúng đơn vị lỗi rồi mở lại (`Release` phần sạch còn lại)**:
  - `sequence_01`: Rework ngoại tham số `cam03` đoạn `frame 8..19` (`SNS`) + Rework kích thước `track 3` đoạn `frame 10..19` (`LBL`).
  - `sequence_03`: Rework đồng bộ thời gian `cam05` toàn đoạn `frame 0..19` (`SNS`/`PRC`) + đảo lại `yaw 180°` cho `track 2` đoạn `frame 6..9` (`LBL`) + đổi lại `track_id 4 <-> 6` đoạn `frame 12..19` (`LBL`).
  - `sequence_04`: Rework thu chiều dài `track 5` đoạn `frame 0..19` từ `9.50 m` về `~4.5 m` (`LBL`) + xóa box ma `track 90` đoạn `frame 4..11` (`MDL`/`LBL`). Cảm biến cả 3 camera đạt chuẩn.
  - `sequence_05`: Rework ngoại tham số `cam01` đoạn `frame 12..19` (`SNS`) + đổi lại `track_id 3 <-> 8` đoạn `frame 15..19` (`LBL`).

## 5. Tổng hợp đóng góp, phần nâng cao (+10đ) và hồ sơ cá nhân

- Chi tiết đóng góp cá nhân và câu trả lời 3 câu Exit ticket nằm trong 4 tệp:
  - `report/team/2A202603337_KhuuMinhPhu.md` (`P1`)
  - `report/team/2A202603317_KieuXuanBac.md` (`P2`)
  - `report/team/2A202604069_VuGiaKhang.md` (`P3`)
  - `report/team/2A202603239_VuVanThang.md` (`P4`)
- **Phần cộng điểm Xưởng tính năng CVAT (`+10 điểm`)**:
  - Hồ sơ đề xuất 4 thẻ tính năng & số đo trước/sau: xem `ket-qua/cvat_features.md`.
  - Mã nguồn chạy thật bằng 1 dòng lệnh trên `sequence_01..04`: `ket-qua/tinh-nang/fusion_cockpit.py` (xuất bảng số `ket-qua/tinh-nang/cockpit_summary.csv` và bảng điều khiển trực quan `ket-qua/tinh-nang/cockpit_dashboard.html` không nhúng ảnh dữ liệu; tự ước lượng góc bù `Δyaw = -0.92 deg` cho `seq01 cam03` kéo lệch `19.0 -> 2.6 px`, ước lượng độ trễ `Δt = +200 ms` cho `seq03 cam05` kéo lệch `11.1 -> 2.5 px`, và giảm ngân sách mở ảnh từ `15/30` xuống `9/30` lượt cho đủ `8/8` cờ).
- **Ghi chú kiểm chứng gợi ý công cụ (theo `RULES.md`)**: Công cụ AI chỉ được tham khảo trên bảng số liệu CSV và mã nguồn Python (không đưa bất kỳ ảnh camera hay ảnh chụp CVAT dữ liệu nào vào AI). Toàn bộ 11/11 cờ (`sequence_01..05`) và mẫu sequence sạch (`sequence_02`) đều do thành viên nhóm trực tiếp mở xem bằng mắt trên CVAT 3D local và trình chiếu khung dây local để tự xác nhận trước khi ra phán quyết.

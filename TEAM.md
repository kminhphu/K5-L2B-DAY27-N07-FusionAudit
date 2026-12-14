# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): N07
- Lớp / Level: L2B
- Nhánh thực hiện: A
- Repo nhóm: `K5-L2B-DAY27-N07-FusionAudit`

## Thành viên

Điền đầy đủ thành viên (4–5 người). Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Khưu Minh Phú | 2A202603337 | phukhuu39@gmail.com | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố) |
|   2 | Kiều Xuân Bắc | 2A202603317 | kieubac2006@gmail.com | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ tên tệp) |
|   3 | Vũ Gia Khang | 2A202604069 | 26ai.khangvg@vinuni.edu.vn | P3 | Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt; kiêm Điều phối) |
|   4 | Vũ Văn Thắng | 2A202603239 | Thangvuvan1708@gmail.com | P4 | Trưởng QC (`qc6.csv`, kiểm mỗi nhận định có một con số) |

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. Trưởng nhật ký là người duy nhất ghi `audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

- Xe đỗ track: Track 1..6 (`speed_ms` từ 0.36 đến 0.58 m/s; cuboid 3D ôm khớp cụm điểm LiDAR, hình chiếu trên `cam01`/`cam03`/`cam05` tại frame 0 chỉ lệch 0.6–3.4 px).
- Xe chạy track: Track 7..10 (`speed_ms` từ 6.77 đến 13.36 m/s; cuboid 3D khớp điểm LiDAR, hình chiếu tại frame 0 chỉ lệch 0.3–3.0 px).
- Nhân chứng đang bất đồng (nếu có): Tại frame 0 của `sequence_01`, cả ba nhân chứng (điểm LiDAR, ảnh 3 camera, cuboid 3D) đều đồng thuận. Bất đồng chỉ xuất hiện ở các frame sau (`cam03` lệch calibration từ frame 8 và `track 3` biến đổi kích thước từ frame 10).

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

```text
report/team/MSSV_HoTen.md
```

Ví dụ: `report/team/2A202603337_KhuuMinhPhu.md`.

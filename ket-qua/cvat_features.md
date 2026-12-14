# Xưởng tính năng CVAT · Nhóm N07 (L2B)

Tài liệu đề xuất và hiện thực tính năng nâng cao cho CVAT 3D từ trải nghiệm kiểm định thực tế của nhóm N07 trên `sequence_01..04`. Chỉ ghi số tổng hợp, không dán ảnh hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Kiểm tra xem camera nào bị lệch hình chiếu và lệch từ frame nào trong một sequence 3D | Phải lướt mù `20 frame × 3 camera = 60` khung ảnh/sequence (`240` khung cho 4 sequence), tốn `~3–4 phút/sequence` | Hiện sẵn bảng **Đèn tín hiệu Camera** (`frame × camera`) tô màu Xanh/Vàng/Đỏ/Tím ngay trên thanh timeline của Job 3D | không |
| 2 | Phân biệt hộp lệch trên ảnh là do xoay camera (Calibration) hay trễ đồng hồ (Time-sync) | Tốn `2–3 lượt mở ảnh` + `~90 giây` tự nhẩm tốc độ từng track trong sidebar Objects (`seq01 cam03` vs `seq03 cam05`) | Tự tách nhóm xe đỗ / xe chạy, chẩn đoán nguyên nhân và ước lượng luôn góc xoay bù `Δyaw` (deg) hoặc độ trễ `Δt` (ms) | không |
| 3 | Cờ `moving_only` bị đứt đoạn sớm khi xe chạy lệch quá cổng ghép `120 px` (`seq03 cam05` dừng ở `frame 9` dù `track 8` vẫn lệch `118.5 px` ở `frame 15`) | Tốn thêm lượt mở ảnh thủ công ở `frame 15` (`~45 giây`, `12 click`) để tránh sửa thiếu đoạn `frame 10..19` | Mở rộng theo dõi quỹ đạo ngoại suy vận tốc cho vật thể chuyển động nhanh và hiển thị cảnh báo xuyên suốt chuỗi bị trễ | không |
| 4 | Nhảy từ dòng cờ CSV sang đúng `(frame, camera, track_id)` trong workspace `Standard 3D` (và bản CVAT `< v2.84` chưa vẽ khung chiếu 2D; bản `v2.85` vẫn ẩn tab `Issues` ở Job 3D) | Tốn trung bình `16–18 click` và `~45 giây` cho mỗi cờ để gõ số frame, bật đúng ảnh camera và dò `track_id` ở cột Objects | Hiện tab **Issues / Auto-QC Flags** ngay trong workspace 3D kèm nút `Next Flag` nhảy thẳng tới frame + highlight cuboid & camera liên quan | không (Issues hiện chỉ hiển thị trên UI Job 2D; kiểm vật lý 3D chưa bản nào có) |

---

## Thẻ 1 · Trạm Chẩn Đoán Hợp Nhất Camera–LiDAR (`Fusion Triage Cockpit`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Ghép **4 ý tưởng** từ lỗi thật & chỗ đau số **1, 2, 3** trong nhật ký (Đèn tín hiệu camera + Bác sĩ xe đỗ/xe chạy + Tự hiệu chỉnh góc `Δyaw` & độ trễ `Δt` + Bộ định tuyến lượt mở ảnh) |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `cam03` · `frame 8..19` (`calib_step = 1.10 deg`, xe đỗ lệch `18.7 px`, xe chạy `20.5 px`); và `sequence_03` · `cam05` · `frame 0..19` (cờ cũ chỉ báo `frame 0..9` `9.7 px`, trong khi `track 8` lệch `118.5 px` ở `frame 15` rồi vượt cổng `120 px`) |
| Họ lỗi | calibration / đồng bộ / thao tác tiết kiệm ngân sách mở ảnh |
| Người gán nhãn đang khổ ở đâu | Khi thấy hộp chiếu lệch khỏi xe trên ảnh ngữ cảnh, người duyệt không biết nên sửa cuboid 3D hay báo lỗi cảm biến, không biết lỗi kéo dài bao nhiêu frame và mở frame nào trước để đỡ tốn ngân sách 30 lượt. |
| Hành vi mong muốn trong CVAT | Khi mở một Job 3D đa camera, CVAT hiển thị thanh nhiệt **Đèn tín hiệu `frame × camera`**, tự tách xe đỗ/xe chạy để chẩn đoán `CALIBRATION` (kèm góc bù `Δyaw`) hay `TIME-SYNC` (kèm độ trễ `Δt` ms), đồng thời gợi ý danh sách lượt mở ảnh tối ưu để người duyệt chỉ cần 1 click xác nhận mỗi lỗi. |
| CVAT hiện có | Từ `v2.84.0` CVAT đọc được sidecar `cvat-image-meta` để chiếu cuboid 3D tĩnh lên từng ảnh liên quan. |
| Còn thiếu | Chưa có thanh nhiệt độ lệch theo chuỗi frame, chưa tách vật tĩnh/vật động để chẩn đoán lỗi ngoại tham số vs đồng bộ thời gian, và chưa có công cụ ước lượng góc lệch/độ trễ ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396), [cvat#5227](https://github.com/cvat-ai/cvat/issues/5227)). |
| Tier | ⭐⭐⭐ + ⭐⭐ (Ghép 4 mô-đun: Đèn tín hiệu + Bác sĩ xe đỗ/chạy + Ước lượng `Δyaw`/`Δt` + Bộ định tuyến mắt người) |

## Thẻ 2 · Khóa Vật Cứng & Kiểm Tra Vật Lý 3D Tức Thời (`Rigid-Body & Physics Guard`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi nhãn thật phát hiện trên `sequence_01`, `sequence_03`, `sequence_04` |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `track 3` · `frame 10..19` (`size_cv = 0.1111`, hộp phình `+25%` từ `4.35 m` lên `5.44 m`); `sequence_03` · `track 2` · `frame 6..9` (`yaw` lật `180.0 deg`); `sequence_03` · `track 4 & 6` · `frame 11..12` (`implied_speed = 84 m/s`); `sequence_04` · `track 90` · `frame 4..11` (`0` điểm LiDAR suốt `8` frame) |
| Họ lỗi | size drift / yaw lật / ID swap / ghost / vật lý |
| Người gán nhãn đang khổ ở đâu | Khi nội suy hoặc chỉnh sửa cuboid qua nhiều frame trong CVAT 3D, người gán nhãn rất dễ vô tình kéo lệch chiều dài một đầu, xoay nhầm mũi hướng `180°`, gán chéo `track_id` hoặc để sót box tiền gán nhãn trống điểm LiDAR mà CVAT không hề cảnh báo. |
| Hành vi mong muốn trong CVAT | Khi người gán nhãn lưu hoặc chuyển frame trong một Track 3D lớp cứng (`Car`), CVAT tự khóa cứng kích thước `(l, w, h)` theo trung vị track, chặn/cảnh báo ngay nếu `yaw` nhảy `> 120°`, vận tốc tâm hộp `> 50 m/s` hoặc số điểm LiDAR trong hộp `< 10` điểm quá `3` frame liên tiếp. |
| CVAT hiện có | Cho phép nội suy vị trí và kích thước cuboid tuyến tính giữa các keyframe trong workspace 3D. |
| Còn thiếu | Chưa có chế độ khóa kích thước vật cứng (`Lock Rigid Dimensions`) trên Track 3D và chưa có bất kỳ bộ kiểm tra quy luật vật lý/hỗ trợ điểm LiDAR nào ở cả bản Community lẫn Enterprise. |
| Tier | ⭐⭐ |

## Thẻ 3 · Tab Issues 3D & Phím Tắt Nhảy Tới Cờ Kế Tiếp (`3D Issues & Next-Flag Navigator`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số **4** trong nhật ký thao tác CVAT |
| Lỗi thật hoặc chỗ đau hôm nay | Trong buổi kiểm định `11` cờ của `sequence_01..05`, mỗi lần chuyển sang một cờ mới nhóm tốn `16–18 click` (`~45 giây`): gõ ô frame, mở danh sách Objects tìm thuộc tính `track_id`, rồi phóng to đúng khung ảnh camera tương ứng |
| Họ lỗi | thao tác CVAT / điều phối kiểm định QA |
| Người gán nhãn đang khổ ở đâu | Dù API server CVAT cho phép tạo Issue qua `POST /api/issues`, giao diện workspace `Standard 3D` lại không hiển thị bảng `Issues`, buộc người duyệt QC phải mở song song bảng tính CSV bên ngoài và dò tay từng frame/track. |
| Hành vi mong muốn trong CVAT | Khi nạp tệp cờ auto-QC (`flags_0N.csv`) hoặc gọi API tạo Issue vào Job 3D, CVAT hiện danh sách cờ ngay bên cạnh tab `Objects`; bấm phím tắt `Alt+N` (`Next Flag`) sẽ nhảy thẳng tới `frame_from`, tự chọn cuboid `track_id` và phóng to camera bị gắn cờ. |
| CVAT hiện có | Đã có REST API `/api/issues` và giao diện review Issues hoàn chỉnh cho các Job ảnh 2D. |
| Còn thiếu | Giao diện workspace `Standard 3D` chưa render danh sách Issues và chưa hỗ trợ neo Issue vào cặp `(cuboid track_id, related_image camXX)` ([cvat#6417](https://github.com/cvat-ai/cvat/issues/6417)). |
| Tier | ⭐⭐ |

## Thẻ 4 · Thanh Trượt Xem Trước Bù Trừ Góc Xoay `Δyaw` & Độ Trễ `Δt` (`Live Calibration/Sync Slider`)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi thật ở `sequence_01 cam03` (`1.10 deg`) & `sequence_03 cam05` (`+200 ms`) và chỗ đau số **2** |
| Lỗi thật hoặc chỗ đau hôm nay | `sequence_01` · `cam03` · `frame 8..19` lệch ngang `19.0 px` (`Δyaw ≈ -0.92 deg`); `sequence_03` · `cam05` · `frame 0..19` lệch xe chạy `11.1–118.5 px` (`Δt ≈ +200 ms`) |
| Họ lỗi | calibration / đồng bộ |
| Người gán nhãn đang khổ ở đâu | Khi nghi ngờ sidecar `camXX.jpg.json` bị lệch góc hoặc lệch đồng hồ, đội QC phải đóng Job, chạy script sửa JSON ở ngoài rồi tạo lại Task CVAT mới (mất `~5 phút` mỗi lần thử) mới thấy được hộp chiếu khớp lại hay chưa. |
| Hành vi mong muốn trong CVAT | Khi bật chế độ QC trong khung ảnh ngữ cảnh của CVAT 3D, người duyệt có 2 thanh trượt xem trước tạm thời `Δyaw (-2°..+2°)` và `Δt (-500..+500 ms)` chỉ tác động lên lớp vẽ khung chiếu 2D (không làm hỏng nhãn 3D gốc), để xác nhận ngay tại chỗ giả thuyết lỗi `SNS` trước khi xuất phiếu `Rework`. |
| CVAT hiện có | Đọc ma trận `intrinsic_matrix` và `extrinsic_matrix` tĩnh từ từng tệp `camXX.jpg.json` khi tải frame. |
| Còn thiếu | Chưa cho phép cộng bù tham số ngoại tại (`ΔR`) hoặc dịch thời gian (`Δt`) trực tiếp trên client viewer ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396)). |
| Tier | ⭐ |

---

## Tính năng đã làm thật: Thẻ số 1 (`Fusion Triage Cockpit`)

**Chạy lại (đúng 1 dòng lệnh ≤ 5 dòng, từ gốc repo):**

```bash
python ket-qua/tinh-nang/fusion_cockpit.py --data data --thresholds ket-qua/thresholds.yaml --out-dir ket-qua/tinh-nang
```

**Đầu ra:**
- Bảng chẩn đoán tóm tắt in ngay ra Terminal + tệp số liệu `ket-qua/tinh-nang/cockpit_summary.csv`.
- Trang bảng điều khiển trực quan `ket-qua/tinh-nang/cockpit_dashboard.html` (mở trực tiếp bằng mọi trình duyệt web, **không nhúng bất kỳ ảnh camera nào**):
  1. **4 bảng nhiệt Đèn tín hiệu Camera** (`20 frame × 3 camera = 240 ô` cho `sequence_01..04`) tô màu Xanh (`OK`), Vàng (`WARN` nhiễu 1 frame), Đỏ (`CALIB`), Tím (`SYNC`).
  2. **Bảng Bác sĩ Xe đỗ / Xe chạy kèm tham số bù tự động**:
     - `sequence_01 cam03 (f8..19)`: chẩn đoán `CALIBRATION (SNS)` trên `12/20` frame, tự quét tìm góc xoay bù **`Δyaw = -0.92 deg`**, kéo độ lệch trung vị xe đỗ từ **`19.0 px` xuống `2.6 px`** (đạt chuẩn `< 8.7 px`).
     - `sequence_03 cam05 (f0..15)`: nhờ cổng theo dõi mở rộng `320 px`, bắt được `16/20` frame có xe chạy lệch đồng bộ (thay vì bị đứt ở `10/20` frame `0..9` như luật `moving_only` cũ), tự ước lượng độ trễ **`Δt = +200 ms`**, kéo độ lệch trung vị xe chạy từ **`11.1 px` xuống `2.5 px`**.
  3. **Bảng Bộ định tuyến lượt mở ảnh (`Eye-Budget Router`)**: chỉ định chính xác `(seq, frame, cam, track_id)` tối ưu cần mở.

**Số đo trước / sau (có mẫu số, so với cách làm cũ của chính nhóm ở T3):**

| Sequence | Trước (cách cũ của nhóm ở T3 / duyệt CVAT) | Sau (có `fusion_cockpit.py`) | Ghi chú cải thiện đo được |
| --- | --- | --- | --- |
| `01` | Dùng **5/30 lượt** mở ảnh (`60` khung ảnh nếu lướt mù); chưa biết góc xoay lệch bao nhiêu độ để bàn giao đội calib | Chỉ cần **3/30 lượt** mở ảnh; ước lượng sẵn **`Δyaw = -0.92 deg`** kéo sai số `cam03 (f8..19)` từ **`19.0 px` còn `2.6 px`** | Tiết kiệm `2/5` lượt mở ảnh; giảm sai số chiếu `19.0 -> 2.6 px` |
| `02` | `60` khung ảnh không có cờ, phải đoán ngẫu nhiên frame để kiểm mẫu (dùng **1/30 lượt**) | Đèn tín hiệu tô Vàng đúng ô nhiễu cao nhất (`cam03 frame 1`, `gap = 4.5 px`), định tuyến đúng **1/30 lượt** tại điểm biên khắt khe nhất | Duyệt `1/60` khung ảnh có căn cứ định lượng rõ ràng |
| `03` | Luật cũ chỉ báo `cam05` ở **`10/20` frame (`f0..9`)**; nhóm tốn **7/30 lượt** mở ảnh (phải mò thêm `frame 15`) | Bắt trọn **`16/20` frame (`f0..15`, toàn bộ các frame còn xe chạy gần trong khung)**; chỉ cần **3/30 lượt**; ước lượng **`Δt = +200 ms`** kéo độ lệch từ **`11.1 px` còn `2.5 px`** | Tiết kiệm `4/7` lượt mở ảnh; khắc phục điểm mù cổng `120 px` |
| `04` | Lướt tìm frame đại diện cho `track 5` và `track 90` (dùng **2/30 lượt**) | Định tuyến thẳng tới frame giữa đoạn lỗi (`frame 9` cho `track 5`, `frame 7` cho `track 90`), dùng **2/30 lượt** | Không phải lướt dò 20 frame trên timeline CVAT |
| **Tổng `01..04`** | **15 / 30 lượt** mở ảnh cho `8/8` cờ (`240` khung nếu lướt mù) | **9 / 30 lượt** mở ảnh vẫn xác nhận đủ **`8/8` cờ** (giảm `6/15 = 40%` lượt mắt người, giữ lại `21/30` lượt dự phòng!) | Tăng hiệu suất xác nhận từ `8/15` lên `8/9` cờ/lượt |

**Giới hạn đã biết:**
1. Phép quét góc `Δyaw` hiện mới tối ưu quanh trục đứng (`yaw` của camera — trục dễ bị va lệch nhất trên giá gắn xe); nếu camera bị lệch đồng thời cả `pitch` hoặc `roll` thì cần mở rộng không gian tìm kiếm lên 3 bậc tự do (Nelder–Mead / Gauss–Newton).
2. Phép ước lượng độ trễ `Δt` dựa trên vận tốc tuyến tính giữa 2 frame liên tiếp của nhãn 3D và phụ thuộc vào sự hiện diện của ít nhất một xe đang chạy (`speed > 1.0 m/s`) trong khung nhìn camera; ở các đoạn đường chỉ toàn xe đỗ (`0` xe chạy), mọi thuật toán hình ảnh đều không thể quan sát được lỗi `Time-sync` (cần kiểm định từ phần cứng PPS/PTP).
3. Công cụ dựa vào hộp 2D tham chiếu (`detections_2d.json`) để tính tâm đối chứng tự động; khi triển khai ngoài thực tế với detector 2D thật có thể gặp nhiễu che khuất (occlusion) làm lệch tâm box 2D ở xe bị khuất một nửa.

**Dùng AI?** Có: dùng trợ lý AI hỗ trợ cấu trúc mã Python và giao diện bảng HTML trên dữ liệu số tổng hợp (tuyệt đối không đưa ảnh camera hay ảnh chụp CVAT vào AI); nhóm tự kiểm chứng lại bằng cách chạy trực tiếp script trên `data/sequence_01..04`, kiểm tra góc `-0.92 deg` khớp với góc cờ `calib_step` (`~1.10 deg`) và độ trễ `+200 ms` (`2` nhịp frame ở `10 Hz`) khớp với khoảng trượt thực tế của `track 8` trên `sequence_03 cam05`.

**Tốn lượt mở ảnh?** **Không (`0` lượt)** — tính năng chỉ đọc tọa độ hình học số và xuất bảng nhiệt/số đo tổng hợp, không hiển thị hay nhúng bất kỳ ảnh camera nào.

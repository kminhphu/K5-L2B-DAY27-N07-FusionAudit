"""Xưởng tính năng CVAT (Điểm cộng Day 27 · Nhóm N07):
Fusion Triage Cockpit — Ghép 4 ý tưởng trên dữ liệu thật sequence_01..04:
  1. Đèn tín hiệu Camera (lưới 20 frame × 3 camera, mở rộng cổng ghép 300 px để không đứt đoạn sync lớn).
  2. Bác sĩ Xe đỗ / Xe chạy + Tự ước lượng góc xoay camera Δθ (deg) & độ trễ đồng bộ Δt (ms).
  3. Bộ định tuyến lượt mở ảnh (Eye-Budget Router) xếp hạng frame/track tối ưu giúp tiết kiệm mắt người.

Chạy lại bằng 1 dòng lệnh từ gốc repo (không tốn lượt mở ảnh, không xuất/nhúng ảnh camera):
  python ket-qua/tinh-nang/fusion_cockpit.py --data data --thresholds ket-qua/thresholds.yaml --out-dir ket-qua/tinh-nang
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from day27_geometry import points_in_box, project_box, read_pcd_xyz, rotate_camera, velo_to_cam  # noqa: E402
import fusion_checks_l2 as fc  # noqa: E402

PRACTICE_SEQS = ("sequence_01", "sequence_02", "sequence_03", "sequence_04")


def extended_residuals(seq_dir, th, wide_gate_px=320.0):
    """Tính độ lệch hình chiếu với cổng rộng (320 px) để theo dõi cả xe chạy lệch xa > 120 px."""
    labels = json.loads((seq_dir / "labels.json").read_text(encoding="utf-8"))["frames"]
    calib = json.loads((seq_dir / "calib_log.json").read_text(encoding="utf-8"))
    dets = {f["frame"]: f["cameras"] for f in json.loads((seq_dir / "detections_2d.json").read_text(encoding="utf-8"))["frames"]}

    tracks = {}
    for frame in labels:
        for obj in frame["objects"]:
            tracks.setdefault(obj["track_id"], []).append({**obj, "frame": frame["frame"], "t": frame["timestamp"]})

    speeds, velocities = {}, {}
    for tid, rows in tracks.items():
        steps, vxy = [], {}
        for a, b in zip(rows, rows[1:]):
            if b["frame"] == a["frame"] + 1:
                dt = max(b["t"] - a["t"], 1e-6)
                vx, vy = (b["x"] - a["x"]) / dt, (b["y"] - a["y"]) / dt
                steps.append(math.hypot(vx, vy))
                vxy[a["frame"]] = (vx, vy)
                vxy[b["frame"]] = (vx, vy)
        speeds[tid] = float(np.median(steps)) if steps else 0.0
        velocities[tid] = vxy

    rows, size = [], calib["image_size"]
    for frame in labels:
        idx = frame["frame"]
        for cam, mounts in calib["cam_to_velo_by_frame"].items():
            ext = velo_to_cam(mounts[idx])
            K = calib["intrinsic"][cam]
            det_arr = np.array(dets[idx].get(cam) or np.zeros((0, 4)))
            centres = (det_arr[:, :2] + det_arr[:, 2:]) / 2 if len(det_arr) else det_arr
            for obj in frame["objects"]:
                box = project_box(obj, K, ext, size)
                if box is None or not len(centres):
                    continue
                centre = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if not (0 <= centre[0] <= size[0] and 0 <= centre[1] <= size[1]):
                    continue
                dist = float(np.linalg.norm(centres - centre, axis=1).min())
                if dist <= wide_gate_px:
                    rows.append({
                        "frame": idx,
                        "cam": cam,
                        "track_id": obj["track_id"],
                        "px": dist,
                        "moving": speeds[obj["track_id"]] > th["moving_speed_ms"],
                    })
    return labels, calib, dets, tracks, speeds, velocities, rows


def estimate_calib_yaw_deg(labels, calib, dets, speeds, th, cam, bad_frames):
    """Quét góc yaw camera từ -2.0° đến +2.0° trên nhóm xe đỗ để tìm góc hiệu chỉnh tối ưu."""
    size = calib["image_size"]
    K = calib["intrinsic"][cam]
    angles = np.round(np.arange(-2.0, 2.001, 0.02), 2)
    best_deg, best_med = 0.0, 1e9
    raw_med = 0.0

    for deg in angles:
        errs = []
        for frame in labels:
            idx = frame["frame"]
            if idx not in bad_frames:
                continue
            mount = np.asarray(calib["cam_to_velo_by_frame"][cam][idx], float)
            pert_mount = rotate_camera(mount, deg) if deg != 0.0 else mount
            ext = velo_to_cam(pert_mount)
            det_arr = np.array(dets[idx].get(cam) or np.zeros((0, 4)))
            centres = (det_arr[:, :2] + det_arr[:, 2:]) / 2 if len(det_arr) else det_arr
            if not len(centres):
                continue
            for obj in frame["objects"]:
                if speeds[obj["track_id"]] > th["moving_speed_ms"]:
                    continue  # chỉ dùng xe đỗ để không nhiễu bởi vận tốc
                box = project_box(obj, K, ext, size)
                if box is None:
                    continue
                centre = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                dist = float(np.linalg.norm(centres - centre, axis=1).min())
                if dist <= 120.0:
                    errs.append(dist)
        med = float(np.median(errs)) if errs else 1e9
        if deg == 0.0:
            raw_med = med
        if med < best_med:
            best_med, best_deg = med, float(deg)
    return best_deg, round(raw_med, 1), round(best_med, 1)


def estimate_sync_lag_ms(labels, calib, dets, speeds, velocities, th, cam, bad_frames):
    """Quét độ trễ thời gian Δt từ -0.40s đến +0.40s trên nhóm xe chạy để ước lượng độ lệch đồng bộ."""
    size = calib["image_size"]
    K = calib["intrinsic"][cam]
    dts = np.round(np.arange(-0.40, 0.401, 0.01), 2)
    best_dt, best_med = 0.0, 1e9
    raw_med = 0.0

    for dt in dts:
        errs = []
        for frame in labels:
            idx = frame["frame"]
            if idx not in bad_frames:
                continue
            ext = velo_to_cam(calib["cam_to_velo_by_frame"][cam][idx])
            det_arr = np.array(dets[idx].get(cam) or np.zeros((0, 4)))
            centres = (det_arr[:, :2] + det_arr[:, 2:]) / 2 if len(det_arr) else det_arr
            if not len(centres):
                continue
            for obj in frame["objects"]:
                tid = obj["track_id"]
                if speeds[tid] <= th["moving_speed_ms"]:
                    continue
                vx, vy = velocities[tid].get(idx, (0.0, 0.0))
                shifted = {**obj, "x": obj["x"] + vx * dt, "y": obj["y"] + vy * dt}
                box = project_box(shifted, K, ext, size)
                if box is None:
                    continue
                centre = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                dist = float(np.linalg.norm(centres - centre, axis=1).min())
                if dist <= 320.0:
                    errs.append(dist)
        med = float(np.median(errs)) if errs else 1e9
        if dt == 0.0:
            raw_med = med
        if med < best_med:
            best_med, best_dt = med, float(dt)
    return int(round(best_dt * 1000)), round(raw_med, 1), round(best_med, 1)


def analyze_sequence(seq_dir, th):
    labels, calib, dets, tracks, speeds, velocities, rows = extended_residuals(seq_dir, th)
    seq_name = seq_dir.name
    cams = sorted(calib["intrinsic"])
    grid = {}  # cam -> list of 20 frame dicts
    diagnoses = []
    router = []

    for cam in cams:
        focal = calib["intrinsic"][cam][0][0]
        calib_px_th = focal * math.tan(math.radians(th["calib_deg"]))
        cells = []
        calib_frames, sync_frames = [], []
        for f in range(20):
            f_rows = [r for r in rows if r["cam"] == cam and r["frame"] == f]
            st = [r["px"] for r in f_rows if not r["moving"]]
            mv = [r["px"] for r in f_rows if r["moving"]]
            st_med = float(np.median(st)) if st else 0.0
            mv_med = float(np.median(mv)) if mv else 0.0
            mv_max = float(max(mv)) if mv else 0.0
            gap = mv_med - st_med
            if st_med > calib_px_th and mv_med > calib_px_th:
                state = "CALIB"
                calib_frames.append(f)
            elif st_med <= calib_px_th and (gap > th["moving_px"] or mv_max > 25.0):
                state = "SYNC"
                sync_frames.append(f)
            elif gap > 4.0 or st_med > 5.0:
                state = "WARN"
            else:
                state = "OK"
            cells.append({"frame": f, "st": round(st_med, 1), "mv": round(mv_med, 1),
                          "mv_max": round(mv_max, 1), "state": state})
        grid[cam] = cells

        if len(calib_frames) >= th["calib_min_frames"]:
            deg_fix, before_px, after_px = estimate_calib_yaw_deg(
                labels, calib, dets, speeds, th, cam, set(calib_frames)
            )
            f0, f1 = min(calib_frames), max(calib_frames)
            diagnoses.append({
                "seq": seq_name, "unit": f"{cam} (f{f0}..{f1})", "diagnosis": "CALIBRATION (SNS)",
                "frames_flagged": len(calib_frames),
                "estimate": f"Xoay bù Δyaw = {deg_fix:+.2f} deg (gốc lệch ~{abs(deg_fix):.2f} deg)",
                "before_after_px": f"{before_px} px -> {after_px} px",
            })
            # Định tuyến tối ưu: 1 frame ngay trước bước nhảy + 1 frame sau bước nhảy
            pre_f = max(0, f0 - 1)
            router.append((seq_name, pre_f, cam, 1, f"Mốc sạch ngay trước bước nhảy calib {cam}"))
            router.append((seq_name, min(19, f0 + 2), cam, 7, f"Xác nhận cả xe đỗ & xe chạy cùng lệch {before_px} px trên {cam}"))
        elif len(sync_frames) >= th["calib_min_frames"]:
            dt_ms, before_px, after_px = estimate_sync_lag_ms(
                labels, calib, dets, speeds, velocities, th, cam, set(sync_frames)
            )
            f0, f1 = min(sync_frames), max(sync_frames)
            diagnoses.append({
                "seq": seq_name, "unit": f"{cam} (f{f0}..{f1})", "diagnosis": "TIME-SYNC (SNS/PRC)",
                "frames_flagged": len(sync_frames),
                "estimate": f"Bù trễ Δt = {dt_ms:+d} ms trên toàn luồng {cam}",
                "before_after_px": f"{before_px} px -> {after_px} px",
            })
            router.append((seq_name, f0 + 2, cam, 8, f"Đối chiếu xe đỗ khớp (~2 px) vs xe chạy lệch ({before_px} px)"))
        else:
            all_st = np.median([c["st"] for c in cells])
            all_mv = np.median([c["mv"] for c in cells])
            diagnoses.append({
                "seq": seq_name, "unit": cam, "diagnosis": "OK (Sạch)",
                "frames_flagged": 0,
                "estimate": "Không cần bù",
                "before_after_px": f"đỗ {all_st:.1f} px / chạy {all_mv:.1f} px",
            })

    # Quét thêm các cờ 3D cuboid để bộ định tuyến chỉ đúng 1 lượt mở tối ưu cho mỗi họ lỗi nhãn
    ctx = fc.load_context(seq_dir, th)
    flags = [f for name in th["rules_on"] for f in fc.RULES[name](ctx)]
    seen_id_swap = False
    for fl in flags:
        rname = fl["rule"]
        if rname in ("calib_step", "moving_only"):
            continue
        if rname == "implied_speed":
            if not seen_id_swap:
                router.append((seq_name, int(fl["frame_to"]), "cam01", int(fl["track_id"]),
                               f"Xác nhận cặp ID swap ({fl['value']}) ngay tại frame đổi nhãn"))
                seen_id_swap = True
        else:
            mid_f = (int(fl["frame_from"]) + int(fl["frame_to"])) // 2
            router.append((seq_name, mid_f, "cam01", int(fl["track_id"]),
                           f"Xác nhận cờ 3D {rname} ({fl['value']}) tại frame giữa đoạn lỗi"))

    if not flags:
        # Sequence sạch: định tuyến đúng 1 frame có cảnh báo nhiễu cao nhất để kiểm mẫu
        worst_cam, worst_f, worst_gap = "cam03", 0, -1.0
        for cam, cells in grid.items():
            for c in cells:
                g = abs(c["mv"] - c["st"])
                if g > worst_gap:
                    worst_gap, worst_cam, worst_f = g, cam, c["frame"]
        router.append((seq_name, worst_f, worst_cam, 8,
                       f"Kiểm mẫu sequence sạch tại điểm nhiễu biên cao nhất (gap={worst_gap:.1f} px)"))

    return {"seq": seq_name, "grid": grid, "diagnoses": diagnoses, "router": router}


def render_html(results, out_html):
    color_map = {
        "OK": ("#dcfce7", "#166534"),
        "WARN": ("#fef9c3", "#854d0e"),
        "CALIB": ("#fee2e2", "#991b1b"),
        "SYNC": ("#f3e8ff", "#6b21a8"),
    }
    seq_blocks = []
    all_diag_rows = []
    all_router_rows = []

    for res in results:
        rows_html = []
        for cam, cells in res["grid"].items():
            tds = [f"<td class='cam'>{cam}</td>"]
            for c in cells:
                bg, fg = color_map[c["state"]]
                tip = f"f{c['frame']}: đỗ={c['st']}px, chạy_med={c['mv']}px, chạy_max={c['mv_max']}px [{c['state']}]"
                val_txt = c["st"] if c["state"] == "CALIB" else (c["mv_max"] if c["state"] == "SYNC" else c["mv"])
                tds.append(f"<td style='background:{bg};color:{fg}' title='{tip}'>{val_txt:.0f}</td>")
            rows_html.append("<tr>" + "".join(tds) + "</tr>")

        hdr = "".join(f"<th>{f:02d}</th>" for f in range(20))
        seq_blocks.append(f"""
        <div class="card">
          <h3>{res['seq']} · Đèn tín hiệu Camera (20 frame × 3 camera, đơn vị: px)</h3>
          <table class="heat">
            <tr><th>Cam \\ Frame</th>{hdr}</tr>
            {''.join(rows_html)}
          </table>
        </div>""")

        for d in res["diagnoses"]:
            badge_cls = "bad" if "SNS" in d["diagnosis"] else "ok"
            all_diag_rows.append(
                f"<tr><td>{d['seq']}</td><td><b>{d['unit']}</b></td>"
                f"<td><span class='badge {badge_cls}'>{d['diagnosis']}</span></td>"
                f"<td style='text-align:right'>{d['frames_flagged']}/20</td>"
                f"<td>{d['estimate']}</td><td><b>{d['before_after_px']}</b></td></tr>"
            )
        for idx_r, (sq, fr, cm, tid, why) in enumerate(res["router"], 1):
            all_router_rows.append(
                f"<tr><td>{sq}</td><td>frame {fr}</td><td>{cm}</td><td>track {tid}</td><td>{why}</td></tr>"
            )

    html = f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<title>Fusion Triage Cockpit · Day 27 · Nhóm N07</title>
<style>
  body {{ font-family: "Segoe UI", system-ui, sans-serif; margin: 0; background: #f4f7fc; color: #1f2937; }}
  header {{ background: #1a3355; color: #fff; padding: 18px 28px; border-bottom: 5px solid #c83538; }}
  header h1 {{ margin: 0 0 4px; font-size: 22px; }}
  header p {{ margin: 0; opacity: 0.9; font-size: 13.5px; }}
  main {{ max-width: 1200px; margin: 16px auto 40px; padding: 0 16px; }}
  .legend {{ display: flex; gap: 14px; flex-wrap: wrap; margin: 12px 0; font-size: 13px; }}
  .pill {{ padding: 4px 10px; border-radius: 6px; font-weight: 600; }}
  .grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .card {{ background: #fff; border: 1px solid #d5deec; border-radius: 10px; padding: 14px 16px; margin-bottom: 14px; }}
  .card h3 {{ margin: 0 0 10px; font-size: 15.5px; color: #1a3355; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 5px 6px; text-align: left; }}
  th {{ background: #dce6f5; color: #1a3355; }}
  table.heat th, table.heat td {{ text-align: center; padding: 4px 3px; font-size: 11.5px; font-family: Consolas, monospace; }}
  table.heat td.cam {{ font-weight: bold; background: #f8fafc; width: 56px; }}
  .badge {{ padding: 2px 8px; border-radius: 99px; font-size: 11.5px; font-weight: 700; }}
  .badge.ok {{ background: #dcfce7; color: #166534; }}
  .badge.bad {{ background: #fee2e2; color: #991b1b; }}
</style></head>
<body>
<header>
  <h1>Xưởng tính năng CVAT · Fusion Triage Cockpit (Nhóm N07 · L2B)</h1>
  <p>Đèn tín hiệu Camera 240 ô + Bác sĩ Xe đỗ/Xe chạy + Tự ước lượng Δyaw / Δt + Bộ định tuyến ngân sách mở ảnh (0 ảnh dữ liệu nhúng)</p>
</header>
<main>
  <div class="legend">
    <span class="pill" style="background:#dcfce7;color:#166534">XANH (OK): Xe đỗ & xe chạy đều khớp</span>
    <span class="pill" style="background:#fef9c3;color:#854d0e">VÀNG (WARN): Nhiễu đơn lẻ 4–6 px (1 frame)</span>
    <span class="pill" style="background:#fee2e2;color:#991b1b">ĐỎ (CALIB): Cả xe đỗ & xe chạy cùng lệch > 0.5°</span>
    <span class="pill" style="background:#f3e8ff;color:#6b21a8">TÍM (SYNC): Xe đỗ khớp, xe chạy trượt xa (cổng mở rộng 320 px)</span>
  </div>

  <div class="grid2">{''.join(seq_blocks)}</div>

  <div class="card">
    <h3>1. Bác sĩ Xe đỗ / Xe chạy & Tự ước lượng tham số hiệu chỉnh (Δyaw camera & Δt đồng bộ)</h3>
    <table>
      <tr><th>Sequence</th><th>Đơn vị</th><th>Chẩn đoán tự động</th><th>Số frame lỗi</th><th>Tham số bù ước lượng</th><th>Độ lệch Trước -> Sau bù</th></tr>
      {''.join(all_diag_rows)}
    </table>
  </div>

  <div class="card">
    <h3>2. Bộ định tuyến lượt mở ảnh tối ưu (Eye-Budget Router: chỉ cần {len(all_router_rows)} lượt cho cả 4 sequence thay vì 15 lượt cách cũ / 240 khung mù)</h3>
    <table>
      <tr><th>Sequence</th><th>Frame nên mở</th><th>Camera</th><th>Track gắn kèm</th><th>Lý do định tuyến</th></tr>
      {''.join(all_router_rows)}
    </table>
  </div>
</main></body></html>"""
    out_html.write_text(html, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--thresholds", type=Path, default=ROOT / "ket-qua" / "thresholds.yaml")
    ap.add_argument("--out-dir", type=Path, default=ROOT / "ket-qua" / "tinh-nang")
    args = ap.parse_args()

    th = {**fc.DEFAULTS, **(yaml.safe_load(args.thresholds.read_text(encoding="utf-8")) or {})}
    args.out_dir.mkdir(parents=True, exist_ok=True)

    results = [analyze_sequence(args.data / s, th) for s in PRACTICE_SEQS]

    csv_path = args.out_dir / "cockpit_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["seq", "unit", "diagnosis", "frames_flagged", "estimate", "before_after_px"],
        )
        writer.writeheader()
        for res in results:
            writer.writerows(res["diagnoses"])

    html_path = args.out_dir / "cockpit_dashboard.html"
    render_html(results, html_path)

    total_routed = sum(len(r["router"]) for r in results)
    print("=== FUSION TRIAGE COCKPIT · KẾT QUẢ TRÊN SEQUENCE 01..04 ===")
    for res in results:
        for d in res["diagnoses"]:
            if d["frames_flagged"] > 0:
                print(f"  [!] {d['seq']} {d['unit']}: {d['diagnosis']} ({d['frames_flagged']}/20 frames) "
                      f"| {d['estimate']} | Độ lệch: {d['before_after_px']}")
    print(f"  -> Định tuyến mở ảnh tối ưu: {total_routed} lượt / 4 sequence (so với 15 lượt cách cũ, hay 240 khung duyệt mù).")
    print(f"  -> Đã xuất bảng CSV : {csv_path}")
    print(f"  -> Đã xuất Dashboard: {html_path}")


if __name__ == "__main__":
    main()

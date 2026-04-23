#!/usr/bin/env python3
"""Compare algorithm runs and inspect input datasets for the Code_MD workspace.

Usage:
  python compare_suite.py inspect-data
  python compare_suite.py run-all
  python compare_suite.py all

Outputs are written to: compare_algorithms_python/results/
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import time
from pathlib import Path
from typing import Iterable

import numpy as np
from scipy.io import loadmat

from algorithms import get_all_jobs
from algorithms.common import Job
from visualization.analysis_utils import ALGORITHM_SPECS, _extract_algorithm_points, _non_dominated_mask
from visualization.paper_csv import generate_paper_figures_from_csv


ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "Instance-and-case-master"
RESULTS_DIR = Path(__file__).resolve().parent / "results"


def ensure_results_dir() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_case_rows(case_csv: Path) -> tuple[str, list[list[str]]]:
    encodings = ["gb18030", "cp936", "utf-8-sig", "latin1"]
    last_error: Exception | None = None
    for enc in encodings:
        try:
            with case_csv.open(encoding=enc, newline="") as f:
                rows = list(csv.reader(f))
            return enc, rows
        except Exception as ex:  # pragma: no cover - best-effort decoding
            last_error = ex
    raise RuntimeError(f"Cannot decode {case_csv}. Last error: {last_error}")


def dms_to_decimal(text: str) -> float | None:
    # Supports values like 106°26'34.4707"
    if not text:
        return None
    pattern = r"^\s*([+-]?\d+(?:\.\d+)?)\D+(\d+(?:\.\d+)?)\D+(\d+(?:\.\d+)?)\D*\s*$"
    m = re.match(pattern, text)
    if not m:
        return None
    deg, mins, secs = map(float, m.groups())
    sign = -1.0 if deg < 0 else 1.0
    deg = abs(deg)
    return sign * (deg + mins / 60.0 + secs / 3600.0)


def inspect_case(case_csv: Path) -> dict:
    enc, rows = load_case_rows(case_csv)
    header = rows[0] if rows else []
    body = rows[1:] if len(rows) > 1 else []

    dd_count = 0
    pd_count = 0
    customer_count = 0
    lon_samples = []
    lat_samples = []

    for row in body:
        code = (row[0] if row else "").strip()
        if code.startswith("DD"):
            dd_count += 1
        elif code.startswith("PD"):
            pd_count += 1
        elif code.isdigit():
            customer_count += 1

        if len(row) >= 3:
            lon = dms_to_decimal(row[1])
            lat = dms_to_decimal(row[2])
            if lon is not None and lat is not None and len(lon_samples) < 5:
                lon_samples.append(lon)
                lat_samples.append(lat)

    return {
        "path": str(case_csv),
        "encoding": enc,
        "rows_total": len(rows),
        "cols": len(header),
        "header": header,
        "dd_count": dd_count,
        "pd_count": pd_count,
        "customer_count": customer_count,
        "sample_lon_decimal": lon_samples,
        "sample_lat_decimal": lat_samples,
    }


def inspect_benchmarks(bench_dir: Path) -> dict:
    try:
        import openpyxl
    except ImportError as ex:  # pragma: no cover - dependency guard
        raise RuntimeError("openpyxl is required for benchmark .xlsx inspection") from ex

    files = sorted(p for p in bench_dir.glob("*.xlsx") if not p.name.startswith("~$"))
    schema_map: dict[str, list[str]] = {}
    details = []
    row_counts = []

    for p in files:
        wb = openpyxl.load_workbook(p, data_only=True, read_only=True)
        ws = wb[wb.sheetnames[0]]
        row_counts.append(ws.max_row)
        header = [ws.cell(1, c).value for c in range(1, ws.max_column + 1)]
        key = f"cols={ws.max_column}|header={tuple(header)}"
        schema_map.setdefault(key, []).append(p.name)

        details.append(
            {
                "file": p.name,
                "sheet": ws.title,
                "rows": ws.max_row,
                "cols": ws.max_column,
                "first_row": header[:12],
            }
        )
        wb.close()

    return {
        "path": str(bench_dir),
        "file_count": len(files),
        "rows_min": min(row_counts) if row_counts else 0,
        "rows_max": max(row_counts) if row_counts else 0,
        "rows_avg": (sum(row_counts) / len(row_counts)) if row_counts else 0,
        "schema_variant_count": len(schema_map),
        "schema_variants": [
            {"schema": k, "files": v, "file_count": len(v)} for k, v in schema_map.items()
        ],
        "sample_files": details[:8],
    }


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _extract_metrics_meta(detail_row: dict) -> dict:
    metas = detail_row.get("meta", [])
    for item in metas:
        if isinstance(item, dict) and "optimized_vehicles" in item:
            return item
    return {}


def _display_metric(value: object) -> object:
    return "N/A" if value is None else value


def write_paper_csv_guide(path: Path, summary: dict) -> None:
    lines: list[str] = []
    lines.append("# Hướng Dẫn Đọc Ảnh (CSV-Paper)")
    lines.append("")
    lines.append("Tài liệu này giải thích cách xem từng loại hình trong bộ visualization sinh từ case.csv.")
    lines.append("")
    lines.append("## Tổng quan")
    lines.append("")
    lines.append(f"- Nguồn dữ liệu: {summary.get('case_csv', '')}")
    lines.append(f"- Thư mục hình: {summary.get('figures_dir', '')}")
    lines.append(f"- Tổng số hình: {len(summary.get('generated_files', []))}")
    lines.append("")
    lines.append("## Ý nghĩa từng loại hình")
    lines.append("")
    lines.append("### 1) *_fig_clustering.png")
    lines.append("- Mục đích: cho thấy phân bố vị trí khách hàng và các kho DD/PD trên bản đồ.")
    lines.append("- Cách đọc nhanh:")
    lines.append("  - Trục ngang: Kinh độ; trục dọc: Vĩ độ.")
    lines.append("  - Đỉnh tam giác/ngôi sao là các kho; các điểm nhỏ là khách hàng.")
    lines.append("  - Màu G1/G2/G3 thể hiện nhóm phục vụ.")
    lines.append("- Ý nghĩa: nhìn được mật độ, cụm khách và khoảng cách tương đối giữa kho và khách.")
    lines.append("")
    lines.append("### 2) *_fig_routes.png")
    lines.append("- Mục đích: mô phỏng tuyến phục vụ cho từng nhóm khách hàng.")
    lines.append("- Cách đọc nhanh:")
    lines.append("  - Đường màu là tuyến di chuyển cho từng nhóm.")
    lines.append("  - Điểm vuông/ngôi sao đánh dấu DD và PD.")
    lines.append("- Ý nghĩa: đánh giá tuyến có bị vòng quá mức, cắt nhau nhiều hay phân bố hợp lý hay không.")
    lines.append("- Lưu ý học thuật: đây là tuyến tái tạo từ CSV theo strategy đại diện của mỗi thuật toán.")
    lines.append("")
    lines.append("### 3) *_fig_metrics.png")
    lines.append("- Mục đích: tổng hợp chỉ số chính để so sánh dễ hiểu.")
    lines.append("- Cột bao gồm: Quãng đường, Tổng giao, Tổng nhận, Số xe tối ưu.")
    lines.append("- Đường đứt thể hiện TOC tối ưu suy ra từ dữ liệu.")
    lines.append("- Ý nghĩa: hình này dùng để thuyết minh trade-off mục tiêu vận hành.")
    lines.append("")
    lines.append("### 4) *_fig_overview.png")
    lines.append("- Mục đích: một trang tổng hợp (a) phân cụm, (b) tuyến, (c) chỉ số.")
    lines.append("- Ý nghĩa: dùng cho slide hoặc chèn trực tiếp vào báo cáo để trình bày một thuật toán.")
    lines.append("")
    lines.append("## Các bước để giải thích khi thuyết trình")
    lines.append("")
    lines.append("1. Bắt đầu từ hình clustering để mô tả bối cảnh dữ liệu (vị trí kho và mật độ khách).")
    lines.append("2. Chuyển sang hình routes để giải thích logic chia nhóm và quãng đường di chuyển.")
    lines.append("3. Kết thúc bằng hình metrics để rút ra nhận xét về chi phí và số xe tối ưu.")
    lines.append("4. Dùng hình overview để tổng kết nhanh cho từng thuật toán.")
    lines.append("")
    lines.append("## Danh sách hình theo thuật toán")
    lines.append("")

    for row in summary.get("details", []):
        algo = row.get("algorithm", "")
        strategy = row.get("strategy", "")
        metric = _extract_metrics_meta(row)
        opt_vehicles = _display_metric(metric.get("optimized_vehicles", "N/A"))
        opt_toc = _display_metric(metric.get("optimized_toc", "N/A"))
        source = _display_metric(metric.get("source", "khong ro"))

        lines.append(f"### {algo}")
        lines.append(f"- Strategy mô phỏng: {strategy}")
        lines.append(f"- Clustering: {row.get('cluster', '')}")
        lines.append("  - Ý nghĩa: xem cụm khách hàng, vị trí kho DD/PD, và mật độ giao/nhận theo từng vùng.")
        lines.append(f"- Routes: {row.get('routes', '')}")
        lines.append("  - Ý nghĩa: xem hình dạng tuyến, mức độ vòng lặp/cắt tuyến, và độ dài tương đối giữa các nhóm phục vụ.")
        lines.append(f"- Metrics: {row.get('metrics', '')}")
        lines.append(f"  - Chỉ số chính: TOC tối ưu = {opt_toc}; số xe tối ưu = {opt_vehicles}; nguồn = {source}.")
        lines.append(f"- Overview: {row.get('overview', '')}")
        lines.append("  - Ý nghĩa: ảnh tóm tắt 1 trang để đưa vào slide hoặc chương đánh giá thực nghiệm.")
        lines.append("")

    lines.append("## Ghi chú về số xe tối ưu")
    lines.append("")
    lines.append("- Trong bộ dữ liệu này, số xe không còn là phép ước lượng chia thô.")
    lines.append("- Pipeline đang giải bài toán chia xe theo từng nhóm trách nhiệm gốc bằng CP-SAT với capacity = 130.")
    lines.append("- Vì vậy, nếu thấy APANSGA-II ra 27 xe, đó là số xe tối ưu thật theo mô hình chia xe đang dùng trong pipeline này.")

    path.write_text("\n".join(lines), encoding="utf-8")


def write_section4_report(path: Path, summary: dict) -> None:
    lines: list[str] = []
    lines.append("# 4. Cài Đặt Thực Nghiệm Và Đánh Giá")
    lines.append("")
    lines.append("## 4.1 Môi trường và dữ liệu")
    lines.append("")
    lines.append("Thực nghiệm được thực hiện trong workspace Python tại thư mục compare_algorithms_python.")
    lines.append(f"Bộ dữ liệu sử dụng là file case.csv: {summary.get('case_csv', '')}.")
    lines.append("Bài toán gồm 6 kho (DD/PD) và 220 khách hàng; mục tiêu là trực quan hóa và so sánh các chiến lược thuật toán trên cùng một ngữ cảnh dữ liệu.")
    lines.append("")
    lines.append("## 4.2 Cấu hình pipeline")
    lines.append("")
    lines.append("Pipeline chạy bằng lệnh: python compare_suite.py visualize-paper.")
    lines.append("Đầu ra gồm 4 ảnh cho mỗi thuật toán: clustering, routes, metrics, overview.")
    lines.append("Số xe tối ưu theo CSV được tính bằng mô hình CP-SAT (capacity = 130) và dùng làm baseline khi output thuật toán không cùng thang đo mục tiêu.")
    lines.append("")
    lines.append("## 4.3 Kết quả định lượng")
    lines.append("")
    lines.append("| Thuật toán | Strategy mô phỏng | TOC tối ưu | Số xe tối ưu | Nguồn chỉ số |")
    lines.append("|---|---|---:|---:|---|")

    for row in summary.get("details", []):
        metric = _extract_metrics_meta(row)
        toc = _display_metric(metric.get("optimized_toc", "N/A"))
        veh = _display_metric(metric.get("optimized_vehicles", "N/A"))
        source = _display_metric(metric.get("source", "N/A"))
        strategy = row.get("strategy", "")
        algo = row.get("algorithm", "")
        lines.append(f"| {algo} | {strategy} | {toc} | {veh} | {source} |")

    lines.append("")
    lines.append("## 4.4 Đánh giá trực quan")
    lines.append("")
    lines.append("- Nhóm ảnh clustering cho thấy cấu trúc không gian của khách hàng và tương quan vị trí với các kho DD/PD.")
    lines.append("- Nhóm ảnh routes phản ánh cách mỗi strategy tạo tuyến phục vụ, từ đó ảnh hưởng đến quãng đường di chuyển.")
    lines.append("- Nhóm ảnh metrics thể hiện đồng thời các chỉ số quãng đường, tổng giao/nhận, TOC và số xe để so sánh nhanh.")
    lines.append("- Ảnh overview hỗ trợ trình bày một thuật toán trên một trang duy nhất, thuận tiện cho phần nhận xét tổng hợp.")
    lines.append("")
    lines.append("## 4.5 Vị trí hình kết quả")
    lines.append("")
    lines.append(f"Toàn bộ hình được lưu tại: {summary.get('figures_dir', '')}")
    lines.append("Danh sách đầy đủ các file ảnh đã sinh được lưu trong paper_csv_viz_report.json.")

    path.write_text("\n".join(lines), encoding="utf-8")


def build_jobs() -> list[Job]:
    return get_all_jobs()


def run_job(job: Job) -> dict:
    start = time.time()
    proc = subprocess.run(
        job.command,
        cwd=str(job.workdir),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    elapsed = round(time.time() - start, 2)

    outputs = [{"path": str(p), "exists": p.exists()} for p in job.expected_outputs]
    stdout_tail = "\n".join(proc.stdout.splitlines()[-25:])

    return {
        "name": job.name,
        "kind": job.kind,
        "return_code": proc.returncode,
        "success": proc.returncode == 0,
        "elapsed_sec": elapsed,
        "expected_outputs": outputs,
        "stdout_tail": stdout_tail,
    }


def run_all_algorithms() -> dict:
    jobs = build_jobs()
    results = []
    for job in jobs:
        print(f"[RUN] {job.name}")
        results.append(run_job(job))

    ok_count = sum(1 for r in results if r["success"])
    return {
        "run_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "success_count": ok_count,
        "total": len(results),
        "results": results,
    }


def write_run_csv(path: Path, report: dict) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["algorithm", "kind", "success", "return_code", "elapsed_sec", "outputs_all_exist"])
        for r in report["results"]:
            all_exist = all(x["exists"] for x in r["expected_outputs"]) if r["expected_outputs"] else True
            w.writerow([r["name"], r["kind"], r["success"], r["return_code"], r["elapsed_sec"], all_exist])


def _hypervolume_2d(points: np.ndarray, ref_x: float = 1.1, ref_y: float = 1.1) -> float:
    """Tinh hypervolume 2D cho bai toan minimization sau khi da normalize."""
    if points.size == 0:
        return 0.0

    pts = np.asarray(points, dtype=float)
    pts = pts[np.isfinite(pts).all(axis=1)]
    if pts.size == 0:
        return 0.0

    pts = pts[(pts[:, 0] <= ref_x) & (pts[:, 1] <= ref_y)]
    if pts.size == 0:
        return 0.0

    pts = pts[np.argsort(pts[:, 0])]
    hv = 0.0
    current_y = ref_y
    for x_value, y_value in pts:
        if y_value < current_y:
            hv += max(ref_x - x_value, 0.0) * (current_y - y_value)
            current_y = y_value
    return float(hv)


def _collect_quality_metrics(run_report: dict) -> dict[str, dict]:
    """Trich xuat cac chi so chat luong Pareto theo tung thuat toan."""
    algorithm_root = ROOT / "algorithm-code-master"
    points_by_algo: dict[str, np.ndarray] = {}

    for spec in ALGORITHM_SPECS:
        points, _ = _extract_algorithm_points(spec, algorithm_root)
        pts = np.asarray(points, dtype=float)
        if pts.ndim == 2 and pts.shape[1] >= 2:
            pts = pts[:, :2]
        else:
            pts = np.empty((0, 2), dtype=float)
        pts = pts[np.isfinite(pts).all(axis=1)] if pts.size else pts
        points_by_algo[spec.name] = pts

    all_points = [pts for pts in points_by_algo.values() if pts.size]
    if all_points:
        merged = np.vstack(all_points)
        ideal = np.min(merged, axis=0)
        nadir = np.max(merged, axis=0)
    else:
        ideal = np.array([0.0, 0.0], dtype=float)
        nadir = np.array([1.0, 1.0], dtype=float)

    span = np.where((nadir - ideal) == 0, 1.0, (nadir - ideal))

    metrics: dict[str, dict] = {}
    max_nd_count = 0
    max_hv = 0.0

    for algo_name, pts in points_by_algo.items():
        if pts.size == 0:
            metrics[algo_name] = {"point_count": 0, "nd_count": 0, "hv_2d": 0.0}
            continue

        unique_pts = np.unique(pts, axis=0)
        nd_mask = _non_dominated_mask(unique_pts)
        nd_points = unique_pts[nd_mask]
        normalized = (nd_points - ideal) / span
        hv = _hypervolume_2d(normalized)
        nd_count = int(nd_points.shape[0])

        max_nd_count = max(max_nd_count, nd_count)
        max_hv = max(max_hv, hv)
        metrics[algo_name] = {
            "point_count": int(unique_pts.shape[0]),
            "nd_count": nd_count,
            "hv_2d": round(hv, 6),
        }

    for algo_name, item in metrics.items():
        nd_norm = (item["nd_count"] / max_nd_count) if max_nd_count else 0.0
        hv_norm = (item["hv_2d"] / max_hv) if max_hv > 0 else 0.0
        item["quality_norm"] = round(0.7 * hv_norm + 0.3 * nd_norm, 6)

    return metrics


def _objective_profile(algorithm_name: str) -> dict[str, str | bool]:
    """Mo ta cap muc tieu duoc trich tu output cua tung thuat toan."""
    mapping = {
        "APANSGA-II": {
            "objective_x": "F1 (tu pareto_rank1)",
            "objective_y": "F2 (tu pareto_rank1)",
            "paper_aligned": True,
        },
        "MOACO": {
            "objective_x": "TD_best",
            "objective_y": "Cost_best",
            "paper_aligned": False,
        },
        "MOGA": {
            "objective_x": "F1",
            "objective_y": "F2",
            "paper_aligned": True,
        },
        "MOPSO": {
            "objective_x": "F1",
            "objective_y": "F2",
            "paper_aligned": False,
        },
        "MOEAD-TS": {
            "objective_x": "F1",
            "objective_y": "F2",
            "paper_aligned": True,
        },
        "MOEA-Python": {
            "objective_x": "cantidad_vehiculos",
            "objective_y": "tiempo_total_vehiculos",
            "paper_aligned": False,
        },
    }
    return mapping.get(
        algorithm_name,
        {
            "objective_x": "F1",
            "objective_y": "F2",
            "paper_aligned": False,
        },
    )


def _extract_paper_strict_points() -> dict[str, dict]:
    """Trich cap (TOC, so xe) neu output hien tai cho phep."""
    algo_root = ROOT / "algorithm-code-master"
    extracted: dict[str, dict] = {}

    # APANSGA-II: theo test_case.m, fit=[f1 f2 Veh], nen 3 cot cuoi cua pareto_rank1 la [F1,F2,Veh]
    apansga_file = algo_root / "3DAPANSGA-II" / "APANSGAII_results.mat"
    if apansga_file.exists():
        mat = loadmat(apansga_file, squeeze_me=True, struct_as_record=False)
        pr = np.asarray(mat.get("pareto_rank1", []), dtype=float)
        points = np.empty((0, 2), dtype=float)
        if pr.ndim == 2 and pr.shape[1] >= 3:
            toc = pr[:, -3]
            veh = pr[:, -1]
            points = np.column_stack([toc, veh])
            points = points[np.isfinite(points).all(axis=1)] if points.size else points
        extracted["APANSGA-II"] = {
            "compatible": bool(points.size),
            "reason": "" if points.size else "khong trich duoc cot [TOC, so xe] tu pareto_rank1",
            "points": points,
        }
    else:
        extracted["APANSGA-II"] = {
            "compatible": False,
            "reason": "thieu file APANSGAII_results.mat",
            "points": np.empty((0, 2), dtype=float),
        }

    # MOACO: chi co Cost_best va TD_best, khong co bien so xe
    extracted["MOACO"] = {
        "compatible": False,
        "reason": "output khong co so xe truc tiep (chi co Cost_best, TD_best)",
        "points": np.empty((0, 2), dtype=float),
    }

    # MOGA: co F1 (chi phi) va sol.Num_Route (so xe)
    moga_file = algo_root / "MOGA" / "MOGA_results.mat"
    if moga_file.exists():
        mat = loadmat(moga_file, squeeze_me=True, struct_as_record=False)
        slp = np.atleast_1d(mat.get("sortedlastpop", [])).ravel()
        rows = []
        for item in slp:
            if hasattr(item, "F1") and hasattr(item, "sol") and hasattr(item.sol, "Num_Route"):
                try:
                    rows.append([float(item.F1), float(item.sol.Num_Route)])
                except Exception:
                    continue
        points = np.asarray(rows, dtype=float) if rows else np.empty((0, 2), dtype=float)
        extracted["MOGA"] = {
            "compatible": bool(points.size),
            "reason": "" if points.size else "khong trich duoc Num_Route tu sortedlastpop",
            "points": points,
        }
    else:
        extracted["MOGA"] = {
            "compatible": False,
            "reason": "thieu file MOGA_results.mat",
            "points": np.empty((0, 2), dtype=float),
        }

    # MOPSO: Results{2} co [f1, f2, so_xe]
    mopso_file = algo_root / "MOPSO" / "MOPSO_results.mat"
    if mopso_file.exists():
        mat = loadmat(mopso_file, squeeze_me=False, struct_as_record=False)
        res = mat.get("Results")
        points = np.empty((0, 2), dtype=float)
        if isinstance(res, np.ndarray) and res.size >= 2:
            try:
                metrics = np.asarray(res[0, 1], dtype=float).reshape(-1)
                if metrics.size >= 3:
                    points = np.asarray([[float(metrics[0]), float(metrics[2])]], dtype=float)
            except Exception:
                pass
        extracted["MOPSO"] = {
            "compatible": bool(points.size),
            "reason": "" if points.size else "khong trich duoc [TOC, so xe] tu Results",
            "points": points,
        }
    else:
        extracted["MOPSO"] = {
            "compatible": False,
            "reason": "thieu file MOPSO_results.mat",
            "points": np.empty((0, 2), dtype=float),
        }

    # MOEAD-TS: EP(i).Cost = [F1, F2], voi F2 la so xe theo MOP2.m
    moead_file = algo_root / "MOEAD-TS" / "MOEAD_TS_results.mat"
    if moead_file.exists():
        mat = loadmat(moead_file, squeeze_me=True, struct_as_record=False)
        ep = np.atleast_1d(mat.get("EP", [])).ravel()
        rows = []
        for item in ep:
            if hasattr(item, "Cost"):
                cost = np.asarray(item.Cost, dtype=float).reshape(-1)
                if cost.size >= 2:
                    rows.append([float(cost[0]), float(cost[1])])
        points = np.asarray(rows, dtype=float) if rows else np.empty((0, 2), dtype=float)
        if points.size and np.allclose(points, 0):
            extracted["MOEAD-TS"] = {
                "compatible": False,
                "reason": "EP.Cost trong file ket qua deu bang 0, du lieu khong hop le de so sanh",
                "points": np.empty((0, 2), dtype=float),
            }
        else:
            extracted["MOEAD-TS"] = {
                "compatible": bool(points.size),
                "reason": "" if points.size else "khong trich duoc Cost tu EP",
                "points": points,
            }
    else:
        extracted["MOEAD-TS"] = {
            "compatible": False,
            "reason": "thieu file MOEAD_TS_results.mat",
            "points": np.empty((0, 2), dtype=float),
        }

    # MOEA-Python: co so xe + thoi gian, khong phai TOC
    extracted["MOEA-Python"] = {
        "compatible": False,
        "reason": "output luu (so xe, tong thoi gian), khong co TOC",
        "points": np.empty((0, 2), dtype=float),
    }

    return extracted


def build_paper_strict_report() -> dict:
    extracted = _extract_paper_strict_points()

    comparable = {k: v["points"] for k, v in extracted.items() if v["compatible"] and v["points"].size}
    all_points = [np.unique(v, axis=0) for v in comparable.values() if v.size]
    if all_points:
        merged = np.vstack(all_points)
        ideal = np.min(merged, axis=0)
        nadir = np.max(merged, axis=0)
    else:
        ideal = np.array([0.0, 0.0], dtype=float)
        nadir = np.array([1.0, 1.0], dtype=float)
    span = np.where((nadir - ideal) == 0, 1.0, (nadir - ideal))

    rows = []
    max_nd = 0
    max_hv = 0.0
    max_points = 0
    tmp_scores: dict[str, dict] = {}

    for name, item in extracted.items():
        points = np.asarray(item["points"], dtype=float)
        if not item["compatible"] or points.size == 0:
            rows.append(
                {
                    "algorithm": name,
                    "paper_strict_compatible": False,
                    "reason": item["reason"],
                    "paper_point_count": 0,
                    "paper_nd_count": 0,
                    "paper_hv_2d": 0.0,
                    "paper_quality_norm": 0.0,
                }
            )
            continue

        points = points[np.isfinite(points).all(axis=1)]
        unique_pts = np.unique(points, axis=0)
        nd_mask = _non_dominated_mask(unique_pts)
        nd_points = unique_pts[nd_mask]
        normalized = (nd_points - ideal) / span
        hv = _hypervolume_2d(normalized)

        nd_count = int(nd_points.shape[0])
        point_count = int(unique_pts.shape[0])
        max_nd = max(max_nd, nd_count)
        max_hv = max(max_hv, hv)
        max_points = max(max_points, point_count)
        tmp_scores[name] = {
            "paper_point_count": point_count,
            "paper_nd_count": nd_count,
            "paper_hv_2d": round(float(hv), 6),
        }
        rows.append(
            {
                "algorithm": name,
                "paper_strict_compatible": True,
                "reason": "",
                "paper_point_count": point_count,
                "paper_nd_count": nd_count,
                "paper_hv_2d": round(float(hv), 6),
                "paper_quality_norm": 0.0,
            }
        )

    for row in rows:
        if row["paper_strict_compatible"]:
            data = tmp_scores[row["algorithm"]]
            nd_norm = (data["paper_nd_count"] / max_nd) if max_nd else 0.0
            hv_norm = (data["paper_hv_2d"] / max_hv) if max_hv > 0 else 0.0
            point_norm = (np.log1p(data["paper_point_count"]) / np.log1p(max_points)) if max_points > 0 else 0.0
            row.update(data)
            # Uu tien hoi tu (HV), bo sung nho cho ND va do phu tap nghiem.
            row["paper_quality_norm"] = round(0.8 * hv_norm + 0.1 * nd_norm + 0.1 * point_norm, 6)

    rows.sort(key=lambda x: (not x["paper_strict_compatible"], -x["paper_quality_norm"], -x["paper_hv_2d"], -x["paper_nd_count"]))
    rank = 0
    for row in rows:
        if row["paper_strict_compatible"]:
            rank += 1
            row["paper_rank"] = rank
        else:
            row["paper_rank"] = "N/A"

    return {
        "run_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "Bao cao strict chi danh gia thuat toan trich duoc cap (TOC, so xe). Paper score = 0.8*HV_norm + 0.1*ND_norm + 0.1*PointCoverage_norm.",
        "rows": rows,
    }


def write_paper_strict_csv(path: Path, report: dict) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "paper_rank",
                "algorithm",
                "paper_strict_compatible",
                "reason",
                "paper_point_count",
                "paper_nd_count",
                "paper_hv_2d",
                "paper_quality_norm",
            ]
        )
        for row in report["rows"]:
            w.writerow(
                [
                    row["paper_rank"],
                    row["algorithm"],
                    row["paper_strict_compatible"],
                    row["reason"],
                    row["paper_point_count"],
                    row["paper_nd_count"],
                    row["paper_hv_2d"],
                    row["paper_quality_norm"],
                ]
            )


def write_paper_strict_markdown(path: Path, report: dict) -> None:
    lines = []
    lines.append("# Bao cao sat bai bao (paper strict)")
    lines.append("")
    lines.append(f"- Run time: {report['run_time']}")
    lines.append(f"- Ghi chu: {report['note']}")
    lines.append("")
    lines.append("| Rank | Algorithm | Compatible | ND Count | HV(2D) | Quality norm | Ly do/ghi chu |")
    lines.append("|---:|---|:---:|---:|---:|---:|---|")
    for row in report["rows"]:
        lines.append(
            f"| {row['paper_rank']} | {row['algorithm']} | {row['paper_strict_compatible']} | {row['paper_nd_count']} | {row['paper_hv_2d']} | {row['paper_quality_norm']} | {row['reason']} |"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def build_quality_report(run_report: dict) -> dict:
    metrics = _collect_quality_metrics(run_report)
    rows = []

    for result in run_report["results"]:
        name = result["name"]
        m = metrics.get(name, {"point_count": 0, "nd_count": 0, "hv_2d": 0.0, "quality_norm": 0.0})
        profile = _objective_profile(name)
        rows.append(
            {
                "algorithm": name,
                "kind": result["kind"],
                "objective_x": profile["objective_x"],
                "objective_y": profile["objective_y"],
                "paper_aligned": bool(profile["paper_aligned"]),
                "pareto_point_count": m["point_count"],
                "pareto_nd_count": m["nd_count"],
                "pareto_hv_2d": m["hv_2d"],
                "quality_norm": m["quality_norm"],
            }
        )

    rows.sort(key=lambda x: (-x["quality_norm"], -x["pareto_hv_2d"], -x["pareto_nd_count"]))
    for idx, row in enumerate(rows, start=1):
        row["quality_rank"] = idx

    paper_rows = [row for row in rows if row["paper_aligned"]]
    for idx, row in enumerate(paper_rows, start=1):
        row["paper_only_rank"] = idx
    for row in rows:
        if "paper_only_rank" not in row:
            row["paper_only_rank"] = "N/A"

    return {
        "run_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "Chi so chat luong: quality_norm = 0.7*HV_norm + 0.3*ND_norm",
        "comparability_note": "paper_aligned=True nghia la cap muc tieu duoc xem la gan voi muc tieu bai bao (chi phi van hanh + so xe)",
        "rows": rows,
    }


def write_quality_csv(path: Path, quality_report: dict) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "quality_rank",
                "algorithm",
                "kind",
                "objective_x",
                "objective_y",
                "paper_aligned",
                "paper_only_rank",
                "pareto_point_count",
                "pareto_nd_count",
                "pareto_hv_2d",
                "quality_norm",
            ]
        )
        for row in quality_report["rows"]:
            w.writerow(
                [
                    row["quality_rank"],
                    row["algorithm"],
                    row["kind"],
                    row["objective_x"],
                    row["objective_y"],
                    row["paper_aligned"],
                    row["paper_only_rank"],
                    row["pareto_point_count"],
                    row["pareto_nd_count"],
                    row["pareto_hv_2d"],
                    row["quality_norm"],
                ]
            )


def write_quality_markdown(path: Path, quality_report: dict) -> None:
    lines = []
    lines.append("# Bao cao chat luong Pareto")
    lines.append("")
    lines.append(f"- Run time: {quality_report['run_time']}")
    lines.append(f"- Ghi chu: {quality_report['note']}")
    lines.append(f"- Luu y: {quality_report['comparability_note']}")
    lines.append("")
    lines.append("| Rank | Paper-only rank | Algorithm | Paper aligned | ND Count | HV(2D) | Quality norm |")
    lines.append("|---:|---:|---|:---:|---:|---:|---:|")
    for row in quality_report["rows"]:
        lines.append(
            f"| {row['quality_rank']} | {row['paper_only_rank']} | {row['algorithm']} | {row['paper_aligned']} | {row['pareto_nd_count']} | {row['pareto_hv_2d']} | {row['quality_norm']} |"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def build_rank_report(run_report: dict) -> dict:
    quality_metrics = _collect_quality_metrics(run_report)
    rows = []

    for r in run_report["results"]:
        outputs_all_exist = all(x["exists"] for x in r["expected_outputs"]) if r["expected_outputs"] else True
        q = quality_metrics.get(r["name"], {"nd_count": 0, "hv_2d": 0.0, "quality_norm": 0.0})

        # Theo dung muc tieu bai bao: uu tien chat luong Pareto, khong uu tien toc do.
        score_success = 10 if r["success"] else 0
        score_output = 10 if outputs_all_exist else 0
        score_quality = round(80 * q["quality_norm"], 2) if (r["success"] and outputs_all_exist) else 0.0

        total_score = round(score_success + score_output + score_quality, 2)

        rows.append(
            {
                "algorithm": r["name"],
                "kind": r["kind"],
                "success": r["success"],
                "outputs_all_exist": outputs_all_exist,
                "elapsed_sec": r["elapsed_sec"],
                "pareto_nd_count": q["nd_count"],
                "pareto_hv_2d": q["hv_2d"],
                "score_success": score_success,
                "score_output": score_output,
                "score_quality": score_quality,
                "score_total": total_score,
            }
        )

    rows.sort(key=lambda x: (-x["score_total"], -x["pareto_hv_2d"], -x["pareto_nd_count"], x["elapsed_sec"]))
    for i, row in enumerate(rows, start=1):
        row["rank"] = i

    return {
        "run_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "Score = 10*success + 10*outputs + 80*quality_norm (quality_norm=0.7*HV_norm+0.3*ND_norm)",
        "rows": rows,
    }


def write_rank_csv(path: Path, rank_report: dict) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "rank",
                "algorithm",
                "kind",
                "success",
                "outputs_all_exist",
                "elapsed_sec",
                "pareto_nd_count",
                "pareto_hv_2d",
                "score_success",
                "score_output",
                "score_quality",
                "score_total",
            ]
        )
        for r in rank_report["rows"]:
            w.writerow(
                [
                    r["rank"],
                    r["algorithm"],
                    r["kind"],
                    r["success"],
                    r["outputs_all_exist"],
                    r["elapsed_sec"],
                    r["pareto_nd_count"],
                    r["pareto_hv_2d"],
                    r["score_success"],
                    r["score_output"],
                    r["score_quality"],
                    r["score_total"],
                ]
            )


def write_rank_markdown(path: Path, rank_report: dict) -> None:
    lines = []
    lines.append("# Bang xep hang thuat toan")
    lines.append("")
    lines.append(f"- Run time: {rank_report['run_time']}")
    lines.append(f"- Cong thuc diem: {rank_report['note']}")
    lines.append("")
    lines.append("| Rank | Algorithm | Success | Outputs | ND Count | HV(2D) | Total |")
    lines.append("|---:|---|:---:|:---:|---:|---:|---:|")
    for r in rank_report["rows"]:
        lines.append(
            f"| {r['rank']} | {r['algorithm']} | {r['success']} | {r['outputs_all_exist']} | {r['pareto_nd_count']} | {r['pareto_hv_2d']} | {r['score_total']} |"
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def inspect_data() -> dict:
    case_csv = DATA_ROOT / "case" / "case.csv"
    bench_dir = DATA_ROOT / "Bench mark instances"
    return {
        "run_time": time.strftime("%Y-%m-%d %H:%M:%S"),
        "case_summary": inspect_case(case_csv),
        "benchmark_summary": inspect_benchmarks(bench_dir),
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dataset inspection and algorithm comparison runner")
    parser.add_argument(
        "action",
        choices=["inspect-data", "run-all", "rerank", "visualize-paper", "all"],
        help="What to execute",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    ensure_results_dir()

    if args.action in {"inspect-data", "all"}:
        data_report = inspect_data()
        write_json(RESULTS_DIR / "data_report.json", data_report)
        print("[OK] Wrote", RESULTS_DIR / "data_report.json")

    if args.action == "run-all":
        run_report = run_all_algorithms()
        write_json(RESULTS_DIR / "run_report.json", run_report)
        write_run_csv(RESULTS_DIR / "run_report.csv", run_report)
        paper_strict_report = build_paper_strict_report()
        write_json(RESULTS_DIR / "paper_strict_report.json", paper_strict_report)
        write_paper_strict_csv(RESULTS_DIR / "paper_strict_report.csv", paper_strict_report)
        write_paper_strict_markdown(RESULTS_DIR / "paper_strict_report.md", paper_strict_report)
        quality_report = build_quality_report(run_report)
        write_json(RESULTS_DIR / "quality_report.json", quality_report)
        write_quality_csv(RESULTS_DIR / "quality_report.csv", quality_report)
        write_quality_markdown(RESULTS_DIR / "quality_report.md", quality_report)
        rank_report = build_rank_report(run_report)
        write_json(RESULTS_DIR / "rank_report.json", rank_report)
        write_rank_csv(RESULTS_DIR / "rank_report.csv", rank_report)
        write_rank_markdown(RESULTS_DIR / "rank_report.md", rank_report)
        print("[OK] Wrote", RESULTS_DIR / "run_report.json")
        print("[OK] Wrote", RESULTS_DIR / "run_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "paper_strict_report.json")
        print("[OK] Wrote", RESULTS_DIR / "paper_strict_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "paper_strict_report.md")
        print("[OK] Wrote", RESULTS_DIR / "quality_report.json")
        print("[OK] Wrote", RESULTS_DIR / "quality_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "quality_report.md")
        print("[OK] Wrote", RESULTS_DIR / "rank_report.json")
        print("[OK] Wrote", RESULTS_DIR / "rank_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "rank_report.md")

    if args.action == "rerank":
        run_report_path = RESULTS_DIR / "run_report.json"
        if not run_report_path.exists():
            raise FileNotFoundError(f"Missing run report: {run_report_path}")

        run_report = json.loads(run_report_path.read_text(encoding="utf-8"))
        paper_strict_report = build_paper_strict_report()
        write_json(RESULTS_DIR / "paper_strict_report.json", paper_strict_report)
        write_paper_strict_csv(RESULTS_DIR / "paper_strict_report.csv", paper_strict_report)
        write_paper_strict_markdown(RESULTS_DIR / "paper_strict_report.md", paper_strict_report)
        quality_report = build_quality_report(run_report)
        write_json(RESULTS_DIR / "quality_report.json", quality_report)
        write_quality_csv(RESULTS_DIR / "quality_report.csv", quality_report)
        write_quality_markdown(RESULTS_DIR / "quality_report.md", quality_report)
        rank_report = build_rank_report(run_report)
        write_json(RESULTS_DIR / "rank_report.json", rank_report)
        write_rank_csv(RESULTS_DIR / "rank_report.csv", rank_report)
        write_rank_markdown(RESULTS_DIR / "rank_report.md", rank_report)
        print("[OK] Wrote", RESULTS_DIR / "paper_strict_report.json")
        print("[OK] Wrote", RESULTS_DIR / "paper_strict_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "paper_strict_report.md")
        print("[OK] Wrote", RESULTS_DIR / "quality_report.json")
        print("[OK] Wrote", RESULTS_DIR / "quality_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "quality_report.md")
        print("[OK] Wrote", RESULTS_DIR / "rank_report.json")
        print("[OK] Wrote", RESULTS_DIR / "rank_report.csv")
        print("[OK] Wrote", RESULTS_DIR / "rank_report.md")

    if args.action in {"visualize-paper", "all"}:
        summary = generate_paper_figures_from_csv(ROOT, RESULTS_DIR)
        write_json(RESULTS_DIR / "paper_csv_viz_report.json", summary)
        write_paper_csv_guide(RESULTS_DIR / "huong_dan_doc_anh_paper_csv.md", summary)
        write_section4_report(RESULTS_DIR / "bao_cao_muc_4_cai_dat_thuc_nghiem_va_danh_gia.md", summary)
        print("[OK] Generated", len(summary["generated_files"]), "paper-style CSV figures")
        print("[OK] Wrote", RESULTS_DIR / "paper_csv_viz_report.json")
        print("[OK] Wrote", RESULTS_DIR / "huong_dan_doc_anh_paper_csv.md")
        print("[OK] Wrote", RESULTS_DIR / "bao_cao_muc_4_cai_dat_thuc_nghiem_va_danh_gia.md")
        for item in summary["generated_files"]:
            print("[OK] Figure", item)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

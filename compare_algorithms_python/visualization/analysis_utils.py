from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.io import loadmat


@dataclass(frozen=True)
class AlgorithmSpec:
    name: str
    folder: str
    results_file: str
    source_plot: str


ALGORITHM_SPECS: list[AlgorithmSpec] = [
    AlgorithmSpec("APANSGA-II", "3DAPANSGA-II", "APANSGAII_results.mat", "APANSGAII_pareto.png"),
    AlgorithmSpec("MOACO", "MOACO", "MOACO_results.mat", "MOACO_pareto.png"),
    AlgorithmSpec("MOGA", "MOGA", "MOGA_results.mat", "MOGA_pareto.png"),
    AlgorithmSpec("MOPSO", "MOPSO", "MOPSO_results.mat", "MOPSO_pareto.png"),
    AlgorithmSpec("MOEAD-TS", "MOEAD-TS", "MOEAD_TS_results.mat", "MOEAD_TS_pareto.png"),
    AlgorithmSpec("MOEA-Python", "MOEA", "MOEA_results.csv", "MOEA_results.png"),
]


def _load_mat(path: Path) -> dict[str, Any]:
    return loadmat(path, squeeze_me=True, struct_as_record=False)


def _as_2d_points(array: Any) -> np.ndarray:
    points = np.asarray(array, dtype=float)
    if points.size == 0:
        return np.empty((0, 2), dtype=float)
    if points.ndim == 1:
        if points.shape[0] < 2:
            return np.empty((0, 2), dtype=float)
        return points.reshape(1, -1)[:, :2]
    if points.shape[1] < 2:
        return np.empty((0, 2), dtype=float)
    return points[:, :2]


def _struct_points(items: Any, field_x: str, field_y: str) -> np.ndarray:
    if items is None:
        return np.empty((0, 2), dtype=float)

    rows: list[list[float]] = []
    for item in np.atleast_1d(items).ravel():
        if hasattr(item, field_x) and hasattr(item, field_y):
            x_value = np.asarray(getattr(item, field_x), dtype=float).reshape(-1)
            y_value = np.asarray(getattr(item, field_y), dtype=float).reshape(-1)
            if x_value.size and y_value.size:
                rows.append([float(x_value[0]), float(y_value[0])])
    if not rows:
        return np.empty((0, 2), dtype=float)
    return np.asarray(rows, dtype=float)


def _non_dominated_mask(points: np.ndarray) -> np.ndarray:
    if points.size == 0:
        return np.zeros((0,), dtype=bool)

    pts = np.asarray(points, dtype=float)
    mask = np.ones(pts.shape[0], dtype=bool)
    for i, candidate in enumerate(pts):
        if not mask[i]:
            continue
        dominates = np.all(pts <= candidate, axis=1) & np.any(pts < candidate, axis=1)
        dominates[i] = False
        if np.any(dominates):
            mask[i] = False
    return mask


def _extract_algorithm_points(spec: AlgorithmSpec, algorithm_root: Path) -> tuple[np.ndarray, Path | None]:
    algo_dir = algorithm_root / spec.folder
    source_plot = algo_dir / spec.source_plot
    results_path = algo_dir / spec.results_file

    if spec.name == "MOEA-Python":
        if not results_path.exists():
            return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None
        frame = pd.read_csv(results_path)
        columns = [column for column in ["cantidad_vehiculos", "tiempo_total_vehiculos"] if column in frame.columns]
        if len(columns) != 2:
            columns = [column for column in ["fitness", "tiempo_total_vehiculos"] if column in frame.columns]
        if len(columns) != 2:
            return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None
        points = frame[columns].apply(pd.to_numeric, errors="coerce").dropna().to_numpy(dtype=float)
        return points[:, :2] if points.size else np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None

    if not results_path.exists():
        return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None

    mat = _load_mat(results_path)

    if spec.name == "APANSGA-II":
        points = _as_2d_points(mat.get("pareto_rank1"))
        if points.shape[0] and points.shape[1] >= 2:
            return points[:, -2:], source_plot if source_plot.exists() else None
        return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None

    if spec.name == "MOACO":
        cost = np.asarray(mat.get("Cost_best"), dtype=float).reshape(-1)
        td = np.asarray(mat.get("TD_best"), dtype=float).reshape(-1)
        if cost.size and td.size:
            return np.column_stack([td, cost]), source_plot if source_plot.exists() else None
        return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None

    if spec.name == "MOGA":
        points = _struct_points(mat.get("sortedlastpop"), "F1", "F2")
        return points, source_plot if source_plot.exists() else None

    if spec.name == "MOPSO":
        points = np.asarray(mat.get("pareto_points"), dtype=float)
        if points.ndim == 2 and points.shape[1] >= 2:
            return points[:, :2], source_plot if source_plot.exists() else None
        rep = _struct_points(mat.get("rep"), "F1", "F2")
        return rep, source_plot if source_plot.exists() else None

    if spec.name == "MOEAD-TS":
        points = _struct_points(mat.get("EP"), "F1", "F2")
        if points.size and not np.allclose(points, 0):
            return points, source_plot if source_plot.exists() else None
        return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None

    return np.empty((0, 2), dtype=float), source_plot if source_plot.exists() else None

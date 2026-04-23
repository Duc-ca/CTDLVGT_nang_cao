from __future__ import annotations

from algorithms.common import ALGO_ROOT, Job, make_matlab_batch


def build_job() -> Job:
    workdir = ALGO_ROOT / "3DAPANSGA-II"
    return Job(
        name="APANSGA-II",
        kind="matlab",
        workdir=workdir,
        command=make_matlab_batch(workdir, "APANSGA_II", "OK_APANSGA2"),
        expected_outputs=[
            workdir / "APANSGAII_results.mat",
            workdir / "APANSGAII_pareto.png",
        ],
    )

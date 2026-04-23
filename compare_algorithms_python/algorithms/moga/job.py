from __future__ import annotations

from algorithms.common import ALGO_ROOT, Job, make_matlab_batch


def build_job() -> Job:
    workdir = ALGO_ROOT / "MOGA"
    return Job(
        name="MOGA",
        kind="matlab",
        workdir=workdir,
        command=make_matlab_batch(workdir, "MOGA", "OK_MOGA"),
        expected_outputs=[
            workdir / "MOGA_results.mat",
            workdir / "MOGA_pareto.png",
        ],
    )

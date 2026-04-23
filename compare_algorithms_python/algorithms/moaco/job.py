from __future__ import annotations

from algorithms.common import ALGO_ROOT, Job, make_matlab_batch


def build_job() -> Job:
    workdir = ALGO_ROOT / "MOACO"
    return Job(
        name="MOACO",
        kind="matlab",
        workdir=workdir,
        command=make_matlab_batch(workdir, "MOACO", "OK_MOACO"),
        expected_outputs=[
            workdir / "MOACO_results.mat",
            workdir / "MOACO_pareto.png",
        ],
    )

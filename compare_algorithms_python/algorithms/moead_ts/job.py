from __future__ import annotations

from algorithms.common import ALGO_ROOT, Job, make_matlab_batch


def build_job() -> Job:
    workdir = ALGO_ROOT / "MOEAD-TS"
    return Job(
        name="MOEAD-TS",
        kind="matlab",
        workdir=workdir,
        command=make_matlab_batch(workdir, "main", "OK_MOEAD_TS"),
        expected_outputs=[
            workdir / "MOEAD_TS_results.mat",
            workdir / "MOEAD_TS_pareto.png",
        ],
    )

from __future__ import annotations

from algorithms.common import ALGO_ROOT, Job, make_matlab_batch


def build_job() -> Job:
    workdir = ALGO_ROOT / "MOPSO"
    return Job(
        name="MOPSO",
        kind="matlab",
        workdir=workdir,
        command=make_matlab_batch(workdir, "MOPSO", "OK_MOPSO"),
        expected_outputs=[
            workdir / "MOPSO_results.mat",
            workdir / "MOPSO_pareto.png",
        ],
    )

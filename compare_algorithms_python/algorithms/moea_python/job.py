from __future__ import annotations

import sys

from algorithms.common import ALGO_ROOT, Job


def build_job() -> Job:
    workdir = ALGO_ROOT / "MOEA"
    return Job(
        name="MOEA-Python",
        kind="python",
        workdir=workdir,
        command=[sys.executable, "script.py"],
        expected_outputs=[
            workdir / "MOEA_results.csv",
            workdir / "MOEA_results.png",
        ],
    )

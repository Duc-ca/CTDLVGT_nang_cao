from __future__ import annotations

from algorithms.apansga2.job import build_job as apansga2_job
from algorithms.moaco.job import build_job as moaco_job
from algorithms.moga.job import build_job as moga_job
from algorithms.moea_python.job import build_job as moea_python_job
from algorithms.moead_ts.job import build_job as moead_ts_job
from algorithms.mopso.job import build_job as mopso_job


def get_all_jobs():
    # Thu tu nay se duoc dung de chay benchmark
    return [
        apansga2_job(),
        moaco_job(),
        moga_job(),
        mopso_job(),
        moead_ts_job(),
        moea_python_job(),
    ]

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


# ROOT tro ve thu muc Code_MD
ROOT = Path(__file__).resolve().parents[2]
ALGO_ROOT = ROOT / "algorithm-code-master"


@dataclass
class Job:
    # Mo ta 1 cong viec chay thuat toan
    name: str
    kind: str  # matlab | python
    workdir: Path
    command: list[str]
    expected_outputs: list[Path]


def matlab_exe() -> str:
    # Cho phep override duong dan MATLAB qua bien moi truong
    return os.environ.get("MATLAB_EXE", r"D:/PhanMemUngDung/MATLAB/bin/matlab.exe")


def make_matlab_batch(workdir: Path, script: str, ok_tag: str) -> list[str]:
    batch = (
        f"try; cd('{workdir.as_posix()}'); addpath(genpath(pwd)); {script}; "
        f"disp('{ok_tag}'); catch ME; disp(['ERR: ' ME.message]); "
        "for k=1:numel(ME.stack), disp(['  at ' ME.stack(k).name ' line ' num2str(ME.stack(k).line)]); end; exit(1); end;"
    )
    return [matlab_exe(), "-batch", batch]

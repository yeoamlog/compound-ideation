from __future__ import annotations

import os
import sys
from pathlib import Path


UTF8 = "utf-8"
PYTHON = sys.executable
BASH = ["bash", "--noprofile", "--norc"]


def bash_path(path: Path | str) -> str:
    resolved = Path(path).resolve()
    if os.name != "nt":
        return str(resolved)

    posix_path = resolved.as_posix()
    if len(posix_path) >= 3 and posix_path[1:3] == ":/":
        drive = posix_path[0].lower()
        return f"/mnt/{drive}{posix_path[2:]}"
    return posix_path

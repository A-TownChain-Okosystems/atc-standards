#!/usr/bin/env python3
"""Run the repository-registry generated-view and profile consistency gates."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    commands = [
        [sys.executable, str(ROOT / "tools/gen_views/generate_repository_views.py"), "--check"],
        [sys.executable, str(ROOT / "tools/consistency/repository_registry_crosscheck.py")],
    ]
    for command in commands:
        result = subprocess.run(command, cwd=ROOT, check=False)
        if result.returncode:
            return result.returncode
    print("REPOSITORY-REGISTRY GATES PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Run the verified cumulative Session 21 reference from any directory."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

if __name__ == "__main__":
    raise SystemExit(
        subprocess.call([sys.executable, str(ROOT / "scripts/session.py"), "run", "21"], cwd=ROOT)
    )

"""Kept for older instructions. Runs the unified installer, scripts/install.py."""

import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--skip-mcp"]
    sys.argv = [str(Path(__file__).with_name("scripts") / "install.py"), *args]
    runpy.run_path(sys.argv[0], run_name="__main__")

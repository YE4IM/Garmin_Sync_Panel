"""Run the Xiaomi weight sync CLI from the repository root."""

from pathlib import Path
import runpy
import sys


def main() -> None:
    root = Path(__file__).resolve().parent / "garmin-weight-sync"
    src = root / "src"
    sys.path.insert(0, str(src))
    sys.argv[0] = str(src / "main.py")
    runpy.run_path(str(src / "main.py"), run_name="__main__")


if __name__ == "__main__":
    main()

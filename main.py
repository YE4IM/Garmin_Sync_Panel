"""Run the Xiaomi weight sync CLI from the repository root."""

import os
from pathlib import Path
import runpy
import sys


_PATH_OPTIONS = ("--config", "--output-dir")


def _resolve_cli_paths(argv: list[str], cwd: Path) -> list[str]:
    """Resolve relative CLI path arguments against the caller's working directory."""
    resolved: list[str] = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        matched_eq = next((opt for opt in _PATH_OPTIONS if arg.startswith(f"{opt}=")), None)
        if matched_eq is not None:
            raw_val = arg.split("=", 1)[1]
            if raw_val:
                abs_val = str((cwd / Path(raw_val).expanduser()).resolve())
                resolved.append(f"{matched_eq}={abs_val}")
            else:
                resolved.append(arg)
            i += 1
            continue

        if arg in _PATH_OPTIONS and i + 1 < len(argv):
            resolved.append(arg)
            raw_val = argv[i + 1]
            abs_val = str((cwd / Path(raw_val).expanduser()).resolve())
            resolved.append(abs_val)
            i += 2
            continue

        resolved.append(arg)
        i += 1
    return resolved


def main() -> None:
    root = Path(__file__).resolve().parent / "garmin-weight-sync"
    src = root / "src"
    original_cwd = Path.cwd()
    sys.argv = [str(src / "main.py"), *_resolve_cli_paths(sys.argv[1:], original_cwd)]
    os.chdir(root)
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))
    runpy.run_path(str(src / "main.py"), run_name="__main__")


if __name__ == "__main__":
    main()

"""Load the skill's persistent, Python-version-specific dependencies; never install."""

from pathlib import Path
import sys


SKILL_ROOT = Path(__file__).resolve().parent.parent
PACKAGES = SKILL_ROOT / "runtime" / f"python-{sys.version_info.major}{sys.version_info.minor}"


def activate() -> None:
    if PACKAGES.is_dir():
        sys.path.insert(0, str(PACKAGES))


def check() -> None:
    activate()
    from importlib.metadata import version
    from markitdown import MarkItDown
    import pdfminer.high_level

    MarkItDown(enable_plugins=False)
    print(f"Python: {sys.executable}")
    print(f"Shared packages: {PACKAGES}")
    print(f"MarkItDown: {version('markitdown')}")
    print("READY (no installation performed)")


if __name__ == "__main__":
    try:
        check()
    except Exception as exc:
        print(f"Runtime check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        print(f"Expected shared packages: {PACKAGES}", file=sys.stderr)
        raise SystemExit(1)

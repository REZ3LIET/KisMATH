"""Import KisMATH's existing modules from inside human_reasoning/.

KisMATH's modules load ``config.toml`` relative to the working directory and
import each other by bare name (``from TextNumbers import TextNumbers``), so
they only import cleanly when ``utils/`` is on ``sys.path`` and the working
directory is the KisMATH root. This module sets both up for the import, then
puts the working directory back.
"""
import os
import sys
from contextlib import contextmanager
from pathlib import Path

KISMATH_ROOT = Path(__file__).resolve().parents[2]
UTILS_DIR = KISMATH_ROOT / "utils"


@contextmanager
def _in_kismath_root():
    previous = os.getcwd()
    if str(UTILS_DIR) not in sys.path:
        sys.path.insert(0, str(UTILS_DIR))
    os.chdir(KISMATH_ROOT)
    try:
        yield
    finally:
        os.chdir(previous)


with _in_kismath_root():
    import toml
    from ParseGSM8K import TracerGSM8K  # noqa: E402  (reused graph builder)

KISMATH_CONFIG = toml.load(KISMATH_ROOT / "config.toml")


def load_draw():
    """Return KisMATH's Draw class (needs a LaTeX install; imported lazily)."""
    with _in_kismath_root():
        from Display import Draw
    return Draw

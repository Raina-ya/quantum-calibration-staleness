"""Make the test suite self-contained.

`python -m unittest discover` (from the repository root) and `python -m pytest`
both work without PYTHONPATH or an editable install: this file puts `src/`
and the repository root on sys.path before any test module is imported.
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
for _path in (_ROOT / "src", _ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

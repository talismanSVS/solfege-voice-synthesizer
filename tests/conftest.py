"""Shared pytest configuration for the SVS test suite.

Makes the ``src/`` layout importable before the project is packaged
(pyproject.toml defines no project metadata yet). Remove once the package is installable.
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

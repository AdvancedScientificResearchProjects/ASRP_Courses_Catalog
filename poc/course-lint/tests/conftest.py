import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FIXTURES = Path(__file__).resolve().parent / "fixtures"
MINIMAL = FIXTURES / "minimal"


@pytest.fixture
def minimal(tmp_path):
    """Копия минимального валидного курса v2 — можно ломать по месту."""
    dst = tmp_path / "course"
    shutil.copytree(MINIMAL, dst)
    return dst

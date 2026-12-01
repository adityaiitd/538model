import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from m4.assumptions import Assumptions  # noqa: E402
from m4.engine import Engine, EngineSize  # noqa: E402


@pytest.fixture(scope="session")
def a():
    return Assumptions({"range_km": 6500.0})


@pytest.fixture(scope="session")
def engine(a):
    # roughly the baseline size; exact size does not matter for these tests
    return Engine(a, EngineSize(capture_area=1.34, core_flow=124.0, duct_area=0.98))


@pytest.fixture(scope="session")
def design(a):
    from m4.sizing import size_design
    return size_design(a, fine=False)

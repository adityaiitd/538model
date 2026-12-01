import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from m4.assumptions import Assumptions  # noqa: E402
from m4.engine import Engine, EngineSize  # noqa: E402


@pytest.fixture(scope="session")
def a():
    return Assumptions({"range_km": 7250.0})          # the Mach 3 baseline at its closing range


@pytest.fixture(scope="session")
def engine(a):
    # roughly the baseline size; exact size does not matter for these tests
    return Engine(a, EngineSize(capture_area=1.2, core_flow=150.0, duct_area=1.0))


@pytest.fixture(scope="session")
def a4():
    """The earlier Mach 4 arrangement: turbojet inside a ram duct. Kept so the ramjet modes stay tested."""
    return Assumptions({"cruise_mach": 4.0, "use_bypass": 1, "takeoff_afterburner": 1, "comp_pr": 8.0,
                        "cruise_alt_auto": 0, "range_km": 6500.0, "inlet_mfr_m1": 0.55, "inlet_aux_frac": 0.0})


@pytest.fixture(scope="session")
def engine4(a4):
    return Engine(a4, EngineSize(capture_area=1.34, core_flow=124.0, duct_area=0.98))


@pytest.fixture(scope="session")
def design(a):
    from m4.sizing import size_design
    return size_design(a, fine=False)

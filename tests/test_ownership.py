import pytest

from experiments.ownership import PLAN, booked, run
from reservation import VARIANTS


@pytest.mark.parametrize("key", VARIANTS)
def test_retention_and_print(key):
    result = run()
    printed = result["E01"][key]
    assert printed["control_remaining"] == printed["control_print"] == list(PLAN[:2])
    assert printed["printed"] == (list(PLAN[:2]) if key in "AB" else [])
    assert printed["remaining"] == ([] if key == "A" else list(PLAN[:2]))
    assert printed["resale"] == ("SUCCESS" if key == "A" else "ALREADY_RESERVED")
    later = result["E02"][key]
    assert later["fresh"] == list(PLAN)
    assert later["retained"] == (later["before"] if key in "BD" else later["fresh"])
    train = booked(VARIANTS[key])
    saved = train.reserved_seats()
    train.cancel("12B")
    assert ("12B" in saved) == (key in "BD")


def test_plan():
    data = run()["E03"]
    assert data["borrowed"]["cancel"] == "UNKNOWN_SEAT"
    assert data["owned"]["cancel"] == "SUCCESS"
    assert data["mutable"] == {"shallow": "99Z", "captured": ["12A"]}

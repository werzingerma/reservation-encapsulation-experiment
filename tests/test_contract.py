import pytest

from reservation import VARIANTS, Result
from reservation.clients import display, manifest, sell


@pytest.mark.parametrize("factory", VARIANTS.values())
def test_round_trip(factory):
    seats = {"12A", "12B", "12C"}
    train = factory(seats)
    seats.clear()
    assert sell(train, "12B") is Result.SUCCESS
    assert sell(train, "12A") is Result.SUCCESS
    assert sell(train, "12A") is Result.ALREADY_RESERVED
    assert sell(train, "99Z") is Result.UNKNOWN_SEAT
    assert train.cancel("99Z") is Result.UNKNOWN_SEAT
    assert train.cancel("12C") is Result.NOT_RESERVED
    assert manifest(train) == ["12A", "12B"]
    assert display(train, "12B")
    assert train.cancel("12B") is Result.SUCCESS
    assert not display(train, "12B")
    assert train.reserved_seats() == {"12A"}

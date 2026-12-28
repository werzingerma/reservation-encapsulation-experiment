"""E01–E03. Each probe owns a fresh instance."""

from reservation import VARIANTS, Result, Snapshot
from reservation.clients import legacy_print, manifest, sell

PLAN = ("12A", "12B", "12C")


def booked(factory):
    train = factory(PLAN)
    for seat in PLAN[:2]:
        assert sell(train, seat) is Result.SUCCESS
    return train


def printer(factory):
    train = booked(factory)
    output = []
    try:
        legacy_print(train, output.append)
    except AttributeError as exc:
        if exc.name != "pop":
            raise
        status = "pop unavailable"
    else:
        status = "completed"
    remaining = manifest(train)
    resale = sell(train, "12A")
    control = booked(factory)
    plain = manifest(control)
    return dict(
        status=status,
        printed=sorted(output),
        remaining=remaining,
        resale=resale.name,
        control_print=plain,
        control_remaining=manifest(control),
    )


def later_booking(factory):
    train = booked(factory)
    saved = train.reserved_seats()
    before = sorted(saved)
    assert sell(train, "12C") is Result.SUCCESS
    return dict(before=before, retained=sorted(saved), fresh=manifest(train))


class BorrowedPlan(Snapshot):
    def __init__(self, seats):
        super().__init__(seats)
        self._seats = seats  # intentional fault at the input boundary


def clear_plan(factory):
    plan = set(PLAN)
    train = factory(plan)
    assert sell(train, "12A") is Result.SUCCESS
    plan.clear()
    return dict(
        after_clear=manifest(train),
        cancel=train.cancel("12A").name,
        book_other=sell(train, "12B").name,
    )


def mutable_element():
    seats = [{"id": "12A"}]
    shallow = seats.copy()
    immutable = frozenset(item["id"] for item in seats)
    seats[0]["id"] = "99Z"
    return dict(shallow=shallow[0]["id"], captured=sorted(immutable))


def run():
    return {
        "E01": {k: printer(f) for k, f in VARIANTS.items()},
        "E02": {k: later_booking(f) for k, f in VARIANTS.items()},
        "E03": {
            "borrowed": clear_plan(BorrowedPlan),
            "owned": clear_plan(Snapshot),
            "mutable": mutable_element(),
        },
    }

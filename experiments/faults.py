"""E05 · Six isolated faults. No changes to the production variants."""

from hypothesis import find, settings
from hypothesis import strategies as st
from hypothesis.errors import NoSuchExample

from reservation import Result, Snapshot

from .ownership import PLAN


class WrongSeat(Snapshot):
    def _mark(self, seat):
        super()._mark("12C" if seat == "12A" else seat)


class LostBooking(Snapshot):
    def _mark(self, seat):
        self._reserved.clear()
        super()._mark(seat)


class Duplicate(Snapshot):
    def try_reserve(self, seat):
        result = super().try_reserve(seat)
        return Result.SUCCESS if result == Result.ALREADY_RESERVED else result


class Unknown(Snapshot):
    def try_reserve(self, seat):
        if seat not in self._seats:
            self._mark(seat)
            return Result.SUCCESS
        return super().try_reserve(seat)


class DestructiveRead(Snapshot):
    def reserved_seats(self):
        result = super().reserved_seats()
        self._reserved.clear()
        return result


class CancelAll(Snapshot):
    def _release(self, seat):
        self._reserved.clear()


CASES = {
    "clean": Snapshot,
    "wrong_seat": WrongSeat,
    "lost_booking": LostBooking,
    "duplicate": Duplicate,
    "unknown": Unknown,
    "destructive_read": DestructiveRead,
    "cancel_all": CancelAll,
}


def counts(factory):
    train = factory(PLAN)
    train.try_reserve("12B")
    assert len(train.reserved_seats()) == 1, "one seat expected"
    train.try_reserve("12A")
    assert len(train.reserved_seats()) == 2, "two seats expected"
    train.cancel("12B")
    assert len(train.reserved_seats()) == 1, "one remaining seat expected"


def examples(factory):
    train = factory(PLAN)
    assert train.try_reserve("12B") is Result.SUCCESS, "book 12B"
    assert train.try_reserve("12A") is Result.SUCCESS, "book 12A"
    assert train.reserved_seats() == {"12A", "12B"}, "exact pair expected"
    assert train.try_reserve("12A") is Result.ALREADY_RESERVED, "duplicate must fail"
    assert train.reserved_seats() == {"12A", "12B"}, "duplicate must preserve both seats"
    assert train.cancel("12B") is Result.SUCCESS, "cancel 12B"
    assert train.reserved_seats() == {"12A"}, "12A must survive cancellation"


IDS = (*PLAN, "99Z")
actions = st.lists(
    st.one_of(
        st.tuples(st.sampled_from(["book", "cancel"]), st.sampled_from(IDS)),
        st.just(("read", None)),
    ),
    min_size=1,
    max_size=12,
)


def check_trace(factory, trace):
    train = factory(PLAN)
    expected = set()
    for op, seat in trace:
        if op == "read":
            assert train.reserved_seats() == expected, "incorrect snapshot"
        else:
            if seat not in PLAN:
                status = Result.UNKNOWN_SEAT
            elif op == "book" and seat in expected:
                status = Result.ALREADY_RESERVED
            elif op == "cancel" and seat not in expected:
                status = Result.NOT_RESERVED
            else:
                status = Result.SUCCESS
                if op == "book":
                    expected.add(seat)
                else:
                    expected.remove(seat)
            observed = train.try_reserve(seat) if op == "book" else train.cancel(seat)
            assert observed is status, "wrong return code"
        assert {s for s in IDS if train.is_reserved(s)} == expected, "incorrect occupancy"


def failure(check, *args):
    try:
        check(*args)
    except AssertionError as error:
        return str(error).splitlines()[0]
    return None


def generated(factory):
    try:
        trace = find(
            actions,
            lambda steps: failure(check_trace, factory, steps) is not None,
            settings=settings(derandomize=True, database=None, deadline=None, max_examples=500),
        )
    except NoSuchExample:
        return None
    return {
        "failure": failure(check_trace, factory, trace),
        "trace": [op if seat is None else f"{op} {seat}" for op, seat in trace],
    }


def run():
    return {
        name: {
            "counts": failure(counts, factory),
            "contract": failure(examples, factory),
            "model": generated(factory),
        }
        for name, factory in CASES.items()
    }

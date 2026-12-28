"""E04. Swap storage under each policy, keeping public consumers unchanged."""

from collections.abc import Set

from reservation import VARIANTS, Result
from reservation.clients import display, manifest, sell

from .ownership import booked


class ListStorage:
    def __init__(self, seats):
        super().__init__(seats)
        self._reserved = []

    def _mark(self, seat):
        self._reserved.append(seat)  # base class has already checked membership


class TakenKeys(Set):
    """Set projection of the true entries. A dict's keys include free seats."""

    def __init__(self, states):
        self.states = states

    def __contains__(self, seat):
        return self.states.get(seat, False)

    def __iter__(self):
        return (seat for seat, taken in self.states.items() if taken)

    def __len__(self):
        return sum(self.states.values())

    @classmethod
    def _from_iterable(cls, items):
        return frozenset(items)


class MapStorage:
    def __init__(self, seats):
        super().__init__(seats)
        self._reserved = dict.fromkeys(self._seats, False)

    def _mark(self, seat):
        self._reserved[seat] = True

    def _release(self, seat):
        self._reserved[seat] = False

    def is_reserved(self, seat):
        return self._reserved.get(seat, False)

    def _occupied(self):
        return TakenKeys(self._reserved)


def combinations():
    for key, policy in VARIANTS.items():
        yield key, "set", policy
        for label, backend in [("list", ListStorage), ("map", MapStorage)]:
            yield key, label, type(backend.__name__ + policy.__name__, (backend, policy), {})


def probe(factory):
    train = booked(factory)
    original = train.reserved_seats()
    shape = isinstance(original, Set) and original == {"12A", "12B"}
    original_members = "12A" in original and "12C" not in original and len(original) == 2
    duplicate = sell(train, "12B")
    first = manifest(train)
    cancelled = train.cancel("12A")
    second = manifest(train)
    return dict(
        set_contract=shape,
        membership=original_members,
        ticket=duplicate is Result.ALREADY_RESERVED and cancelled is Result.SUCCESS,
        display=not display(train, "12A")
        and display(train, "12B")
        and not display(train, "12C"),
        printer=first == ["12A", "12B"] and second == ["12B"],
        printed_after_cancel=second,
        retained=sorted(original),
    )


def run():
    return {f"{key}-{storage}": probe(factory) for key, storage, factory in combinations()}

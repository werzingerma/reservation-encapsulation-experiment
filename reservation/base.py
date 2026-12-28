from abc import ABC, abstractmethod
from collections.abc import Set
from enum import Enum, auto


class Result(Enum):
    SUCCESS = auto()
    UNKNOWN_SEAT = auto()
    ALREADY_RESERVED = auto()
    NOT_RESERVED = auto()


class Train(ABC):
    def __init__(self, seats):
        self._seats = frozenset(seats)
        self._reserved = set()

    def is_reserved(self, seat):
        return seat in self._reserved

    def try_reserve(self, seat):
        if seat not in self._seats:
            return Result.UNKNOWN_SEAT
        if self.is_reserved(seat):
            return Result.ALREADY_RESERVED
        self._mark(seat)
        return Result.SUCCESS

    def cancel(self, seat):
        if seat not in self._seats:
            return Result.UNKNOWN_SEAT
        if not self.is_reserved(seat):
            return Result.NOT_RESERVED
        self._release(seat)
        return Result.SUCCESS

    def _mark(self, seat):
        self._reserved.add(seat)

    def _release(self, seat):
        self._reserved.remove(seat)

    def _occupied(self):
        return self._reserved

    @abstractmethod
    def reserved_seats(self) -> Set[str]:
        """Return occupied IDs. Each variant specifies ownership and freshness."""

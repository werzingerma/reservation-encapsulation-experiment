from .base import Train


class Snapshot(Train):
    def reserved_seats(self):
        return frozenset(self._occupied())

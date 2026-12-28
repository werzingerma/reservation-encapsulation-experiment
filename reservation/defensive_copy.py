from .base import Train


class DefensiveCopy(Train):
    def reserved_seats(self):
        return set(self._occupied())

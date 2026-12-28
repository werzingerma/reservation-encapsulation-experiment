from .base import Train


class Direct(Train):
    def reserved_seats(self):
        return self._reserved

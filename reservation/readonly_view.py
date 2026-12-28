from collections.abc import Set

from .base import Train


class ReadOnlySetView(Set):
    def __init__(self, source):
        self.__source = source

    def __len__(self):
        return len(self.__source)

    def __contains__(self, item):
        return item in self.__source

    def __iter__(self):
        return iter(self.__source)

    @classmethod
    def _from_iterable(cls, items):
        return frozenset(items)


class Live(Train):
    def reserved_seats(self):
        return ReadOnlySetView(self._occupied())

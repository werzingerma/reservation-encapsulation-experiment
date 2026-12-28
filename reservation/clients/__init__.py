"""Consumers depend only on public operations."""


def sell(train, seat):
    return train.try_reserve(seat)


def display(train, seat):
    return train.is_reserved(seat)


def manifest(train):
    return sorted(train.reserved_seats())


def legacy_print(train, emit):
    pending = train.reserved_seats()
    while pending:
        emit(pending.pop())

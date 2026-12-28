"""Force the check/write gap in a real two-thread race, without sleeps."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock

from reservation import Result, Snapshot
from reservation.clients import sell


class Split(Snapshot):
    def __init__(self, plan):
        super().__init__(plan)
        self.checked = Barrier(2, timeout=10)

    def _mark(self, seat):
        # Both callers have passed the original availability check.
        self.checked.wait()
        super()._mark(seat)


class Locked(Snapshot):
    def __init__(self, plan):
        super().__init__(plan)
        self.lock = Lock()

    def try_reserve(self, seat):
        with self.lock:
            return super().try_reserve(seat)


def compete(factory):
    train = factory(["12A"])
    ready = Barrier(2, timeout=10)

    def buy():
        ready.wait()
        return sell(train, "12A")

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(buy) for _ in range(2)]
        answers = [task.result(timeout=25) for task in futures]
    return {
        "confirmed": answers.count(Result.SUCCESS),
        "rejected": answers.count(Result.ALREADY_RESERVED),
        "occupied": sorted(train.reserved_seats()),
    }


def run(repetitions=25):
    output = {}
    for case in (Split, Locked):
        trials = [compete(case) for _ in range(repetitions)]
        output[case.__name__] = {
            "trials": trials,
            "double_confirmations": sum(t["confirmed"] == 2 for t in trials),
        }
    return output

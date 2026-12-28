"""E06 · run with PYTHONHASHSEED=19; one local process, randomized blocks."""

import argparse
import gc
import json
import os
import platform
import random
import timeit
import tracemalloc
from pathlib import Path

import pyperf

from reservation import VARIANTS

SIZES = [100, 1000, 10000, 100000, 1000000]
OPS = {"get": "fetch()", "scan": "for seat in result: pass", "lookup": "key in result"}


def calibrate(timer, target):
    loops = 1
    while True:
        t = timer.timeit(loops)
        if t >= target or loops >= 10_000_000:
            return loops
        loops *= max(2, min(20, int(target / max(t, 1e-9))))


def peak(timer):
    tracemalloc.start()
    try:
        timer.timeit(1)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def measure(size, quick):
    plan = [str(i) + "A" for i in range(size)]
    # One fully booked store for all four readers. No timed operation mutates it.
    raw = set(plan)
    cases = {}
    for variant, factory in VARIANTS.items():
        train = factory(())
        train._seats = frozenset(raw)
        train._reserved = raw
        result = train.reserved_seats()
        assert result == raw
        for op, stmt in OPS.items():
            name = f"{size}-{variant}-{op}"
            timer = timeit.Timer(
                stmt, globals={"fetch": train.reserved_seats, "result": result, "key": plan[-1]}
            )
            cases[name] = timer
    gc.collect()
    loops = {name: calibrate(t, 0.001 if quick else 0.025) for name, t in cases.items()}
    times = {name: [] for name in cases}
    peaks = {name: [] for name in cases}
    rng = random.Random(19 + size)
    order = list(cases)
    for _ in range(3 if quick else 9):
        rng.shuffle(order)
        for name in order:
            times[name].append(cases[name].timeit(loops[name]) / loops[name])
    for _ in range(3):
        for name, timer in cases.items():
            peaks[name].append(peak(timer))
    runs = []
    for name, values in times.items():
        meta = {
            "name": name,
            "loops": loops[name],
            "unit": "second",
            "python_version": platform.python_version(),
            "platform": platform.system() + " " + platform.machine(),
        }
        runs.append(
            pyperf.Benchmark([pyperf.Run(values, metadata=meta, collect_metadata=False)])
        )
    return runs, peaks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    if os.environ.get("PYTHONHASHSEED") != "19":
        parser.error("Set PYTHONHASHSEED=19 for reproducible set layouts")
    dest = Path(".measurements")
    dest.mkdir(exist_ok=True)
    benchmarks = []
    peaks = {}
    for size in SIZES[:2] if args.quick else SIZES:
        batch, memory = measure(size, args.quick)
        benchmarks.extend(batch)
        peaks.update(memory)
        print(size, "occupied seats measured", flush=True)
    pyperf.BenchmarkSuite(benchmarks).dump(str(dest / "timing.json"), replace=True)
    (dest / "memory.json").write_text(
        json.dumps(peaks, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()

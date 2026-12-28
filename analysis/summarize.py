"""Regenerate the 60-cell summary from published pyperf runs and allocation samples."""

import csv
import json
import statistics as stats
from pathlib import Path

import pyperf

from benchmarks.measure import OPS, SIZES
from reservation import VARIANTS


def summarize(root=Path("results/raw")):
    suite = pyperf.BenchmarkSuite.load(str(root / "timing.json"))
    memory = json.loads((root / "memory.json").read_text())
    expected = {f"{n}-{v}-{op}" for n in SIZES for v in VARIANTS for op in OPS}
    assert set(suite.get_benchmark_names()) == set(memory) == expected
    for bench in suite:
        name = bench.get_name()
        size, variant, task = name.split("-")
        times = [t * 1e9 for t in bench.get_values()]
        peaks = memory[name]
        assert len(times) == 9 and min(times) > 0 and len(peaks) == 3 and min(peaks) >= 0
        q1, med, q3 = stats.quantiles(times, n=4, method="inclusive")
        yield dict(
            seats=int(size),
            variant=variant,
            operation=task,
            q1_ns=round(q1, 3),
            median_ns=round(med, 3),
            q3_ns=round(q3, 3),
            median_peak_bytes=stats.median(peaks),
        )


if __name__ == "__main__":
    rows = list(summarize())
    with Path("results/processed/measurements.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

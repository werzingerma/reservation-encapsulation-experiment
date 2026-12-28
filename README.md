# Reservation · Abstraction and encapsulation

[![Check reservations](https://github.com/werzingerma/reservation-encapsulation-experiment/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/werzingerma/reservation-encapsulation-experiment/actions/workflows/tests.yml)
[German field report](https://werzingerma.github.io/#/software-architecture/1/2/reservierung) · [Protocol](docs/protocol.md) · [Evidence](docs/results.md) · [Reproduce](docs/reproduction.md)

**The same printer produced two identical lists. Only one run left both reservations intact.** This small Python experiment explores who can change a query result, which point in time it represents, and how to test either promise.

```python
from reservation import Direct
from reservation.clients import legacy_print, manifest

train = Direct(["12A", "12B", "12C"])
train.try_reserve("12A")
train.try_reserve("12B")
printed = []
legacy_print(train, printed.append)
print(sorted(printed), manifest(train))  # ['12A', '12B'] []
```

Try `Snapshot` with the non-destructive `manifest` instead. The old printer tries to remove elements with `pop()` and cannot consume immutable results.

| Query | Can edit result? | Changes train via pop? | Sees 12C booked later? |
|---|---|---|---|
| [A · Direct](reservation/direct.py) | yes | yes | yes |
| [B · Defensive copy](reservation/defensive_copy.py) | yes | no | no |
| [C · Live view](reservation/readonly_view.py) | no | no | yes |
| [D · Frozen snapshot](reservation/immutable_snapshot.py) | no | no | no |

## Repeat the study

```sh
git clone https://github.com/werzingerma/reservation-encapsulation-experiment.git
cd reservation-encapsulation-experiment
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m analysis.replay
uv run --locked python -m analysis.summarize
git diff --exit-code -- results/processed
```

## Explore the experiments

| Probe | Observation |
|---|---|
| [E01 · Legacy printer](experiments/ownership.py) | A silently allows resale. C and D reject the destructive operation. |
| [E02 · Late booking](experiments/ownership.py) | Both C and D block edits. Only D preserves the earlier occupancy of these two. |
| [E03 · Constructor input](experiments/ownership.py) | Clearing a borrowed plan strands an existing reservation. |
| [E04 · Storage swap](experiments/representation.py) | Returning a full dictionary directly prints even the free seats. |
| [E05 · Six faults](experiments/faults.py) | Count checks caught 3, contract examples 5 and generated sequences 6. |
| [E06 · Costs](benchmarks/measure.py) | Creating a snapshot of a million IDs took 37.5 ms at the median. |
| [Bonus · Two ticket machines](experiments/race.py) | Two confirmations, one occupied seat. A lock around check and write kept one winner. |

[Protocol before implementation](https://github.com/werzingerma/reservation-encapsulation-experiment/tree/protocol-v1) · [Four original policies](https://github.com/werzingerma/reservation-encapsulation-experiment/tree/baseline-v1) · [All observations](results/processed/observations.json) · [60 measurement cells](results/processed/measurements.csv)

![Median retrieval costs at one million occupied seats, in German](results/charts/get.png)
![Median traversal costs for an already fetched result, in German](results/charts/scan.png)

The white segment shows the interquartile range. The two charts share a linear scale. Both use a synthetic stress case on one machine. See [methods and limits](docs/results.md) before comparing small differences.

# What the experiments actually measure

[Plan and predictions](protocol.md) · [Machine-readable observations](../results/processed/observations.json) · [Measurement summary](../results/processed/measurements.csv)

## E01–E03 · Ownership on both sides

Each run starts fresh. The old printer consumes the result with pop. We compare printed IDs in sorted order because sets do not promise a particular order. A and B print both IDs. A empties the actual set and the subsequent sale succeeds. B consumes its private copy. C and D reject pop before emitting anything. A second run with sorted iteration prints both IDs and leaves both bookings intact in **every** variant.

Hold a result, then sell 12C. A and C now show three bookings, B and D still show two. Fresh queries show three across the board. A view is live between operations. Concurrent mutation during iteration is outside this contract.

Clear the input set after selling 12A. The deliberately borrowed plan still lists 12A as occupied but now rejects both cancellation and a new booking as unknown. Taking a frozen copy of string IDs fixes this. In a separate list of mutable records, a shallow copy shares the edited record. Capturing the string IDs preserves the original 12A.

## E04 · Three backends, twelve combinations

The [mixins](../experiments/representation.py) change internal representation only. The existing duplicate check now also prevents duplicate list entries; removal stays the same. In the full map, false denotes a free seat. B, C and D read a projection that includes true entries only. C retains live behavior; B and D retain snapshots. Consumers are identical across all runs.

A bypasses that projection. Its list passes the three consumer scenarios but fails set equality. Its map additionally fails membership and printing: after cancelling 12A, only 12B should appear, yet the printer shows 12A, 12B and 12C. The ticket machine and single-seat display still work. These are observations of specific uses, not a proof of equivalence or of equal cost.

## E05 · What killed each fault?

Each subclass changes one behavior of D. The control passes every suite. A cell is positive only if the suite raised an assertion. The generated search runs Hypothesis find with up to 500 examples, a maximum of twelve steps, shrinking and no database. After each action an independent set model checks result codes and occupancy through point queries. Read actions additionally compare the snapshot. See [exact traces and failed assertions](../results/processed/observations.json).

| Fault | Count | Contract | Model | Counterexample found |
|---|:---:|:---:|:---:|---|
| Wrong seat | — | yes | yes | book A |
| Lost booking | yes | yes | yes | book A, book B |
| Repeat confirmed | — | yes | yes | book A twice |
| Unknown accepted | — | — | yes | book 99Z |
| Read clears store | yes | yes | yes | book A, read |
| Cancel clears store | yes | yes | yes | book A, book B, cancel A |

A and B in these traces mean seats 12A and 12B. The count suite only checks sizes 1, 2, 1. Its repeated reads expose the destructive query indirectly. The fixed contract scenario checks exact seats, duplicates and cancellation but never tries an unknown seat. One explicit 99Z example closes that gap. The common baseline tests already include this case; only the three isolated suites in faults.py are scored here. Different coverage and budgets prevent any general ranking.

## E06 · Time and allocation

CPython 3.13.2 on Windows AMD64, Intel Core i9-9900K. One process, one synthetic fully booked set per size, prebuilt string IDs, fixed hash seed 19. Each variant sees the same store. Only the read paths are timed. A pre-bound query is called and its result discarded (including release); a separate empty loop visits an existing result; a third operation tests one known-present key on that result. The lookup excludes retrieval. No sorting, printing, network or disk I/O. A real application would ask is_reserved for a single ID.

Each timeit loop count is calibrated to about 25 ms or longer. Nine blocks per size shuffle all twelve cases with a seeded RNG. Values are seconds per operation stored as pyperf runs. The CSV converts to nanoseconds and uses inclusive quartiles. The median of three separate tracemalloc peaks per cell includes timer overhead, excludes pre-existing objects and does not measure total process memory. Small peaks are dominated by harness overhead. String objects are shared.

| One million | Get | Iterate | Hit | Get peak |
|---|---:|---:|---:|---:|
| A | 48 ns | 53.7 ms | 28 ns | 48 B |
| B | 37.8 ms | 53.2 ms | 28 ns | 32.0 MiB |
| C | 233 ns | 52.5 ms | 94 ns | 128 B |
| D | 37.5 ms | 53.2 ms | 28 ns | 32.0 MiB |

At 100 IDs D took 0.93 µs. At a million its middle half was 37.1–37.9 ms. B and D overlap; there is no meaningful winner here. A and C avoid a full copy but all four still visit a million items. These are repeated measurements on a working desktop, not independent hosts or service-level latency estimates.

## Bonus · The missing observation

Two real threads start together. For the split version a second barrier forces both callers through the availability check before either writes. Each confirms 12A and set insertion leaves one ID. With a single shared lock around try_reserve there is one success and one rejection. All 25 trials per case matched these outcomes. This constructs a counterexample, not an estimate of race frequency. The lock only coordinates these two reservation calls on one instance. Cancellation, multiple processes, durable storage and retries require additional design.

## Background

The [companion article](https://werzingerma.github.io/#/software-architecture/1/2) contains the bibliography. The probes apply [MIT's representation independence](https://web.mit.edu/6.102/www/sp26/classes/06-abstract-data-types/), [representation exposure](https://web.mit.edu/6.102/www/sp26/classes/07-abstraction-functions-rep-invariants/), [Bloch's defensive copying example](https://github.com/jbloch/effective-java-3e-source-code/blob/master/src/effectivejava/chapter8/item50/Period.java) and [Meyer's contracts](https://bertrandmeyer.com/OOSC2/). All train code and measurements are specific to this experiment.

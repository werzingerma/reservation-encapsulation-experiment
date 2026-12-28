# Protocol · before running the experiments

Train has a fixed set of unique seat IDs (strings). Initially no seats are taken. A successful reservation adds exactly the requested seat. Unknown IDs and double bookings fail without changing anything. Cancellation removes exactly one booked seat. Queries have no side effects. Operations are sequential except in the bonus.

Three consumers exercise this API. A ticket machine trusts the result of try_reserve, a display checks current membership and a printer needs the set at the instant of retrieval. Order is the printer's responsibility. The minimum read contract is a set of occupied IDs, with membership, length, iteration and set equality. No public mutation of a query result may change the train. Stability over time is an **additional** printer requirement. No deliberate access to private Python attributes.

| Variant | Can edit result? | Can affect train by editing? | Sees later bookings? | Expected retrieval cost (set) |
|---|---|---|---|---|
| A · direct | yes | yes | yes | constant |
| B · copy | yes | no | no | linear |
| C · read-only view | no | no | yes | constant |
| D · frozen snapshot | no | no | no | linear |

## Independent probes

1. **E01** · Try a destructive printer. Record output, rejected operation, remaining bookings and the next sale separately. Run a non-destructive printer as a control.
2. **E02** · Retain the query result, book 12C, observe both that result and a fresh query.
3. **E03** · Change constructor inputs after booking, with and without a copy. Repeat with a mutable element.
4. **E04** · Replace the set by a list and a full seat map. Keep consumers fixed. Check shape, contents, membership, cancellation and repeated booking. Count exposed differences separately from application failures.
5. **E05** · Run count checks, explicit contract examples and generated action sequences against a clean implementation and six single faults. Count only observed assertion failures. Record counterexamples. These are illustrative suites, not a ranking of testing techniques.
6. **E06** · Compare retrieval, full traversal and one successful lookup separately at 100, 1,000, 10,000, 100,000 and 1,000,000 occupied seats. Record elapsed time and peak additional traced Python allocations; report medians and quartiles. No claims about real train sizes.
7. **Bonus** · Force two machines to compete over 12A. Count confirmations as well as final occupancy. Contrast a split check/write with one locked operation.

The point of reference is the [article](https://werzingerma.github.io/#/software-architecture/1/2). Performance experiments use the set implementation only. No databases, network failures or distributed transactions.

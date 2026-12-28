# Reproduce the results

Use Python 3.13 and uv at the repository root. The read policies themselves need only the standard library. Use a normal interpreter with assertions enabled.

```sh
uv sync --locked
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest -q
uv run --locked python -m analysis.replay
uv run --locked python -m analysis.summarize
git diff --exit-code -- results/processed
uv run --locked python -m analysis.charts
```

Replay writes the E01–E05 observations and both sets of 25 bonus trials. Summarize reads the published pyperf runs and memory samples. The last command draws the German figures. Font rendering can differ across platforms.

## Measure your own machine

PowerShell:

```powershell
$env:PYTHONHASHSEED="19"
uv run --locked python -m benchmarks.measure
```

Bash:

```sh
PYTHONHASHSEED=19 uv run --locked python -m benchmarks.measure
```

New raw files go to `.measurements/`. A subsequent run replaces these local files. The published data stays intact. For a smoke test append `--quick` (two sizes, three samples each; unsuitable for the full summarizer). After a **full** run, inspect or summarize local samples as follows.

```sh
uv run python -m pyperf show .measurements/timing.json
uv run python -c "from analysis.summarize import summarize; from pathlib import Path; print(*summarize(Path('.measurements')), sep=chr(10))"
```

Compare magnitudes and distributions, not exact times. See [study limitations](results.md).

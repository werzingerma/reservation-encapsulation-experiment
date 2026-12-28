from analysis.summarize import summarize


def test_published_runs():
    cells = list(summarize())
    assert len(cells) == 60
    assert all(r["q1_ns"] <= r["median_ns"] <= r["q3_ns"] for r in cells)

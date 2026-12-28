from experiments.faults import CASES, check_trace, failure, run


def test_detection_and_replay():
    results = run()
    assert not any(results["clean"].values())
    assert {k for k, v in results.items() if v["counts"]} == {
        "lost_booking",
        "destructive_read",
        "cancel_all",
    }
    assert {k for k, v in results.items() if not v["contract"]} == {"clean", "unknown"}
    for key, results_for_fault in results.items():
        if key == "clean":
            continue
        model = results_for_fault["model"]
        steps = [(s.split()[0], s.split()[1] if " " in s else None) for s in model["trace"]]
        assert failure(check_trace, CASES[key], steps) == model["failure"]

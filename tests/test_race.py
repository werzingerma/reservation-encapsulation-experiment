from experiments.race import run


def test_forced_interleaving():
    outcome = run(5)
    for name, winners in [("Split", 2), ("Locked", 1)]:
        for response in outcome[name]["trials"]:
            assert response == dict(confirmed=winners, rejected=2 - winners, occupied=["12A"])

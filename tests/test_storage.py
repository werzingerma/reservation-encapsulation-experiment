import pytest

from experiments.representation import combinations, probe


@pytest.mark.parametrize("key,storage,factory", list(combinations()))
def test_storage(key, storage, factory):
    obs = probe(factory)
    assert obs["display"] and obs["ticket"]
    assert obs["set_contract"] == (key != "A" or storage == "set")
    assert obs["membership"] == obs["printer"] == (key != "A" or storage != "map")
    if key != "A":
        assert obs["retained"] == (["12B"] if key == "C" else ["12A", "12B"])

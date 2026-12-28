import json
from pathlib import Path

from experiments import faults, ownership, race, representation


def replay():
    return {
        **ownership.run(),
        "E04": representation.run(),
        "E05": faults.run(),
        "bonus": race.run(),
    }


if __name__ == "__main__":
    path = Path("results/processed/observations.json")
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(replay(), indent=2) + "\n", encoding="utf-8", newline="\n")
    print(path)

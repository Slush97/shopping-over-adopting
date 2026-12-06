"""Aggregate data/outcomes_clean.csv into docs/data/dashboard.json for the dashboard.

Standard library only. Run from the repository root:

    python scripts/build_data.py

The browser never sees row-level data: it gets outcome counts by
species x year x age group x month, plus counts by breed x year x age group.
Every rate on the dashboard is computed from these counts.
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "outcomes_clean.csv"
OUT = ROOT / "docs" / "data" / "dashboard.json"

SPECIES = ["Dog", "Cat"]
AGES = ["Under 1 yr", "1-3 yr", "4-7 yr", "8+ yr"]
OUTCOMES = ["Adoption", "Transfer", "Return to Owner", "Euthanasia", "Other"]
BREED_MIN = 500  # breeds below this many outcomes (2014-2024) are left out of the breed table


def main():
    with SRC.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    years = sorted({int(r["outcome_year"]) for r in rows})
    y0 = years[0]

    # cube[(species, year, age, month)] -> counts per outcome type
    cube = defaultdict(Counter)
    breed_total = Counter()
    for r in rows:
        key = (SPECIES.index(r["animal_type"]), int(r["outcome_year"]) - y0,
               AGES.index(r["age_group"]), int(r["outcome_date"][5:7]))
        cube[key][r["outcome_type"]] += 1
        breed_total[(r["animal_type"], r["breed"])] += 1

    breeds = sorted((k for k, n in breed_total.items() if n >= BREED_MIN), key=lambda k: -breed_total[k])
    breed_index = {k: i for i, k in enumerate(breeds)}

    # breed_cube[(breed, year, age)] -> [outcomes, adoptions, returns to owner]
    breed_cube = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        b = breed_index.get((r["animal_type"], r["breed"]))
        if b is None:
            continue
        cell = breed_cube[(b, int(r["outcome_year"]) - y0, AGES.index(r["age_group"]))]
        cell[0] += 1
        cell[1] += r["adopted"] == "TRUE"
        cell[2] += r["outcome_type"] == "Return to Owner"

    adopted = sum(r["adopted"] == "TRUE" for r in rows)
    data = {
        "meta": {
            "source": "City of Austin Open Data Portal, Austin Animal Center Outcomes",
            "rows": len(rows),
            "adopted": adopted,
            "species": SPECIES,
            "years": years,
            "ages": AGES,
            "outcomes": OUTCOMES,
            "breed_min": BREED_MIN,
        },
        # [species, year index, age index, month 1-12, count per OUTCOMES entry...]
        "cube": [list(k) + [c[o] for o in OUTCOMES] for k, c in sorted(cube.items())],
        "breeds": [{"species": s, "name": b, "n": breed_total[(s, b)]} for s, b in breeds],
        # [breed index, year index, age index, outcomes, adoptions, returns to owner]
        "breed_cube": [list(k) + v for k, v in sorted(breed_cube.items())],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"{len(rows):,} rows, {adopted:,} adopted ({adopted / len(rows):.2%})")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB): "
          f"{len(data['cube'])} cube cells, {len(breeds)} breeds")


if __name__ == "__main__":
    main()

"""Check that docs/data/dashboard.json reconciles with data/outcomes_clean.csv.

Run after build_data.py:  python scripts/check_data.py
Recomputes the headline numbers straight from the CSV, then from the JSON the
dashboard reads, and fails if any pair differs. Also checks the figures quoted
in the presentation and README.
"""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader((ROOT / "data" / "outcomes_clean.csv").open(newline="", encoding="utf-8")))
data = json.loads((ROOT / "docs" / "data" / "dashboard.json").read_text(encoding="utf-8"))
meta = data["meta"]
SP, AGES, OUT = meta["species"], meta["ages"], meta["outcomes"]
ADOPT, RTO = OUT.index("Adoption") + 4, OUT.index("Return to Owner") + 4
failures = []


def check(label, from_csv, from_json):
    ok = from_csv == from_json
    print(f"{'ok ' if ok else 'FAIL'} {label}: csv={from_csv} json={from_json}")
    if not ok:
        failures.append(label)


def csv_stats(pred):
    sub = [r for r in rows if pred(r)]
    return len(sub), sum(r["adopted"] == "TRUE" for r in sub), sum(r["outcome_type"] == "Return to Owner" for r in sub)


def json_stats(pred):
    cells = [c for c in data["cube"] if pred(c)]
    return sum(sum(c[4:]) for c in cells), sum(c[ADOPT] for c in cells), sum(c[RTO] for c in cells)


def rate(stats, digits=1):
    return round(stats[1] / stats[0] * 100, digits)


check("total outcomes / adoptions / RTO", csv_stats(lambda r: True), json_stats(lambda c: True))
for i, s in enumerate(SP):
    check(f"{s} totals", csv_stats(lambda r: r["animal_type"] == s), json_stats(lambda c: c[0] == i))
for yi, y in enumerate(meta["years"]):
    check(f"{y} totals", csv_stats(lambda r: r["outcome_year"] == str(y)), json_stats(lambda c: c[1] == yi))
for ai, a in enumerate(AGES):
    check(f"{a} totals", csv_stats(lambda r: r["age_group"] == a), json_stats(lambda c: c[2] == ai))
for m in range(1, 13):
    check(f"month {m} totals", csv_stats(lambda r: int(r["outcome_date"][5:7]) == m), json_stats(lambda c: c[3] == m))
check("outcome mix", Counter(r["outcome_type"] for r in rows),
      Counter({o: sum(c[4 + k] for c in data["cube"]) for k, o in enumerate(OUT)}))
for bi, b in enumerate(data["breeds"]):
    sub = csv_stats(lambda r: r["animal_type"] == b["species"] and r["breed"] == b["name"])
    cells = [c for c in data["breed_cube"] if c[0] == bi]
    check(f"breed {b['species']}/{b['name']}", sub, tuple(sum(c[k] for c in cells) for k in (3, 4, 5)))

# Figures quoted in the deck, report and README (rounded to whole points there).
dog, cat = SP.index("Dog"), SP.index("Cat")
quoted = {
    "overall adoption rate 50.8%": (rate(json_stats(lambda c: True)), 50.8),
    "dog rate 50.3%": (rate(json_stats(lambda c: c[0] == dog)), 50.3),
    "dogs under 1: 61%": (rate(json_stats(lambda c: c[0] == dog and c[2] == 0), 0), 61),
    "dogs 8+: 29%": (rate(json_stats(lambda c: c[0] == dog and c[2] == 3), 0), 29),
    "cats 1-3: 39%": (rate(json_stats(lambda c: c[0] == cat and c[2] == 1), 0), 39),
    "April: 41%": (rate(json_stats(lambda c: c[3] == 4), 0), 41),
    "December: 59%": (rate(json_stats(lambda c: c[3] == 12), 0), 59),
    "dogs 2014 -> 2024: 43 -> 66": ((rate(json_stats(lambda c: c[0] == dog and c[1] == 0), 0),
                                     rate(json_stats(lambda c: c[0] == dog and c[1] == 10), 0)), (43, 66)),
    "cats 2014 -> 2024: 37 -> 64": ((rate(json_stats(lambda c: c[0] == cat and c[1] == 0), 0),
                                     rate(json_stats(lambda c: c[0] == cat and c[1] == 10), 0)), (37, 64)),
}
pit = next(i for i, b in enumerate(data["breeds"]) if b["name"] == "Pit Bull Mix")
pit_cells = [c for c in data["breed_cube"] if c[0] == pit]
quoted["Pit Bull Mix: 9,726 outcomes, 43%"] = ((sum(c[3] for c in pit_cells),
                                               round(sum(c[4] for c in pit_cells) / sum(c[3] for c in pit_cells) * 100)), (9726, 43))
for label, (got, want) in quoted.items():
    check(label, want, got)

print(f"\n{len(failures)} failure(s)" if failures else "\nall checks passed")
raise SystemExit(1 if failures else 0)

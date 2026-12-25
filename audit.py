"""Compare the printed tables with their controls, keeping the logged AP40 output distinct.

Conventions (also used by the README, the viewer and the tests):
  delta pp     = run - control                    (absolute change, AP points on the 0-100 scale)
  delta rel %  = 100 * (run / control - 1)        (relative change)
  delta time % = 100 * (run_ms / control_ms - 1)  (negative = shorter training iteration)
"""

from pathlib import Path
import csv
from statistics import mean

ROOT = Path(__file__).resolve().parent


def results():
    """Rows of data/kitti.csv (144 rows transcribed from printed tables 6-11)."""
    with (ROOT / "data/kitti.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def compare(row):
    """Absolute change in AP points (pp) of one row against its own control."""
    return float(row["experiment"]) - float(row["baseline"])


def relative(row):
    """Relative change in percent of the control."""
    return 100 * (float(row["experiment"]) / float(row["baseline"]) - 1)


def time_change(row):
    """Relative change of the mean training-iteration time, in percent."""
    return 100 * (float(row["experiment_ms"]) / float(row["baseline_ms"]) - 1)


def logged():
    """Rows of data/appendix.csv (logged AP40 of the combined run, docs/ap40.png)."""
    with (ROOT / "data/appendix.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def table11_vs_log():
    """Every printed table-11 cell next to the logged value.

    kind is "exact", "rounding" (the log rounds half-up to the printed value),
    "truncation" (the log truncates to it) or "mismatch" (neither).
    """
    log = {(r["category"], r["metric"]): r for r in logged()}
    out = []
    for r in results():
        if r["table"] != "11":
            continue
        printed = r["experiment"]
        value = log[(r["category"], r["metric"])][r["difficulty"].lower()]
        p, v = round(float(printed) * 100), round(float(value) * 10000)
        if p * 100 == v:
            kind = "exact"
        elif (v + 50) // 100 == p:
            kind = "rounding"
        elif v // 100 == p:
            kind = "truncation"
        else:
            kind = "mismatch"
        out.append((r["category"], r["metric"], r["difficulty"], printed, value, kind))
    return out


def audit():
    rows = results()
    print("Run vs its own control, 3D AP40 Moderate (Car for tables 6-9, Overall for 10-11)")
    for table in range(6, 12):
        subset = [r for r in rows if int(r["table"]) == table]
        category = "Car" if table < 10 else "Overall"
        r = next(
            r
            for r in subset
            if r["category"] == category
            and r["metric"] == "3d"
            and r["difficulty"] == "Moderate"
        )
        print(
            f"{r['variant']:14} {category:8} {r['baseline']} -> {r['experiment']}"
            f"  delta {compare(r):+.2f} pp ({relative(r):+.2f} %)"
            f"  time {r['baseline_ms']} -> {r['experiment_ms']} ms"
            f"  delta time {time_change(r):+.2f} %"
        )
    print("Combined run, 3D AP40 Moderate (logged AP40, docs/ap40.png, strict-threshold block)")
    scores = [float(r["moderate"]) for r in logged() if r["metric"] == "3d"]
    print(f"Mean of classes {mean(scores[:3]):.4f} | logged {scores[3]:.4f}")
    print("Printed table 11 vs log (cells that are not exact or rounding)")
    for category, metric, difficulty, printed, value, kind in table11_vs_log():
        if kind in ("truncation", "mismatch"):
            print(f"  {category:10} {metric:4} {difficulty:8} printed {printed:>6}  log {value:>7}  {kind}")


if __name__ == "__main__":
    audit()

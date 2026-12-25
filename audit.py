"""Compare the published tables, keeping the raw log distinct."""

from pathlib import Path
import csv
from statistics import mean

ROOT = Path(__file__).resolve().parent


def results():
    with (ROOT / "data/kitti.csv").open() as source:
        return list(csv.DictReader(source))


def compare(row):
    return float(row["experiment"]) - float(row["baseline"])


def audit():
    rows = results()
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
        speed = 100 * (1 - float(r["experiment_ms"]) / float(r["baseline_ms"]))
        print(
            f"{r['variant']:14} {category:8} 3D Moderate {compare(r):+.2f} pp   time saved {speed:+.2f}%"
        )
    print("Combined • 3D Moderate (Appendix B)")
    with (ROOT / "data/appendix.csv").open() as f:
        scores = [
            float(r["moderate"]) for r in csv.DictReader(f) if r["metric"] == "3d"
        ]
    print(f"Mean of classes {mean(scores[:3]):.4f} | logged {scores[3]:.4f}")


if __name__ == "__main__":
    audit()

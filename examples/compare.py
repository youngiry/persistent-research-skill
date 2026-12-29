"""Fictional matched libraries. Print pair-level differences in changes, in visits."""
import csv
import sys
from pathlib import Path
from statistics import mean


def compare(path):
    values = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            key = (row["pair"], row["site"], row["period"])
            if key in values or not key[0] or key[1] not in ("extended", "usual") or key[2] not in ("before", "after"):
                raise ValueError(f"Check pair, site and period: {key}")
            day, evening = int(row["day"]), int(row["evening"])
            if min(day, evening) < 0:
                raise ValueError("Negative visits")
            values[key] = (day, evening, day + evening)
    pairs = sorted({key[0] for key in values})
    if len(pairs) < 2 or len(values) != 4 * len(pairs):
        raise ValueError("Need two or more complete pairs; missing differs from zero")
    result = []
    for pair in pairs:
        def change(site, index):
            return values[pair, site, "after"][index] - values[pair, site, "before"][index]
        result.append([change("extended", j) - change("usual", j) for j in range(3)])
    out = ["pair,day,evening,total"]
    for label, data in zip(pairs + ["mean"], result + [list(map(mean, zip(*result)))]):
        out.append(",".join([label] + [f"{v:g}" for v in data]))
    for i, pair in enumerate(pairs):
        omit = result[:i] + result[i+1:]
        out.append(",".join(["omit_" + pair] + [f"{mean(c):g}" for c in zip(*omit)]))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(compare(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("visits.csv")), end="")

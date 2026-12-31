"""Check published Isfahan aggregates offline with Python 3.10 or newer."""

import csv
import hashlib
from datetime import date
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
DIGESTS = {
    "date_pairs.csv": "40466aa5344f785f5506fc5cabfd7750e5b732f3403ce3dbae59103b47ebdbc9",
    "bins.csv": "03b86bda82840c120afd9adb09c997d3d0bf9f5fc49790a6c427e17c79e91742",
    "correspondences.csv": "5e5a6d0c4f58af8288d9c06640d868bf30fb4dcfeeba48d4a48b7d325d47ceee",
    "windows.csv": "fcc5ff53dcf62e01c6d52037b634688d021ab9ca337adda8a0c86721e0246ea4",
}
THRESHOLDS = (1, 5, 10, 20, 50)


def check(test, reason):
    if not test:
        raise SystemExit("Check failed — " + reason)


def read(name):
    with (FOLDER / name).open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        next(rows)
        yield from rows


def load():
    groups = {}
    for name, gap, *bins in read("bins.csv"):
        key = (name, int(gap))
        check(
            key not in groups and len(bins) == 6 and all(v.isdecimal() for v in bins),
            "invalid row " + name,
        )
        groups[key] = tuple(map(int, bins))
    return groups


def result(group, gap=3, cut=10):
    """The last three bins contain counts of at least 10 lower serials."""
    cells = TABLE[group, gap]
    return sum(cells[1 + THRESHOLDS.index(cut) :]), sum(cells)


def partition(whole, *parts):
    for gap in (3, 7):
        rows = [TABLE[part, gap] for part in parts]
        check(tuple(map(sum, zip(*rows))) == TABLE[whole, gap], "partition of " + whole)


def check_date_pairs():
    totals = {label: [] for label in ("paired", "all", "u50", "65plus")}
    for early, late, later_count, group, below, above in read("date_pairs.csv"):
        check(
            (date.fromisoformat(late) - date.fromisoformat(early)).days == 3
            and int(later_count) >= 10,
            "date pair",
        )
        check(min(int(below), int(above)) >= 0, "negative count")
        totals[group].append((early, int(above), int(above) + int(below)))
    print("Exactly three days apart, above the tenth number on the later date")
    for name, pairs in totals.items():
        check(len({r[0] for r in pairs}) == len(pairs) == 3, "date coverage")
        n = sum(r[1] for r in pairs)
        total = sum(r[2] for r in pairs)
        check(
            (n, total) == result("jan_" + name),
            "direct and cumulative tests differ for " + name,
        )
        print(f"{name:10}", *(f"{a}/{b}" for _, a, b in pairs), f"  total {n}/{total}")
    print()


def main():
    check_date_pairs()
    for name in sorted({k[0] for k in TABLE}):
        gaps = sorted(d for g, d in TABLE if g == name)
        check(len({sum(TABLE[name, d]) for d in gaps}) == 1, "cohort size in " + name)
        for cut in THRESHOLDS:
            counts = [result(name, d, cut)[0] for d in gaps]
            check(
                counts == sorted(counts, reverse=True),
                "nesting of thresholds in " + name,
            )
    for prefix in ("jan", "cross_jan"):
        partition(prefix + "_all", prefix + "_paired", prefix + "_rest")
    for name in ("jan_u50", "jan_paired"):
        partition(name, name + "_grave", name + "_no_grave")
    partition("jan_u50", "jan8_u50", "jan9_u50", "jan10_u50")
    partition("jan_u50", "jan_g1_u50", "jan_g2_u50")
    for gap in (3, 7):
        known = [TABLE[name, gap] for name in ("jan_u50", "jan_50to64", "jan_65plus")]
        residual = [n - sum(ks) for n, ks in zip(TABLE["jan_all", gap], zip(*known))]
        check(min(residual) >= 0 and sum(residual) == 1, "one missing age")
    print("Series 04                          >=10 lower serials, by minimum date gap")
    for name in (
        "jan_paired",
        "jan_rest",
        "jan_all",
        "jan_paired_u50",
        "before_u50",
        "jan_u50",
        "jan_50to64",
        "jan_65plus",
        "after_u50",
        "jan_u50_grave",
        "jan_u50_no_grave",
        "jan_older_comparators_u50",
        "jan_strict",
    ):
        n, total = result(name)
        print(
            f"{name:31} 3 days   {n:3}/{total:<4} ({n / total:5.1%})   7 days   {result(name, 7)[0]:3}/{total}"
        )
    print(
        "\nUnder 50 in series 04, counts by date gap and minimum number of lower serials"
    )
    print("days", *(f"{k:>5}" for k in THRESHOLDS))
    for d in (2, 3, 5, 7, 10, 14):
        print(f"{d:4}", *(f"{result('jan_u50', d, k)[0]:5}" for k in THRESHOLDS))
    print("\nAcross serial years, minimum three days and ten lower serials")
    for name in (
        "cross_jan_paired",
        "cross_jan_u50",
        "cross_jan_all",
        "max_records_u50",
        "max_under50_u50",
        "jan2024_all",
        "jan2025_all",
        "dey1403_all",
        "other1402_u50",
        "other1403_u50",
        "other1404_u50",
        "other1405_u50",
    ):
        n, total = result(name)
        print(f"{name:31} {n}/{total} ({n / total:.1%})")
    periods = {
        name: (int(paired), int(paired) + int(rest))
        for name, paired, rest in read("correspondences.csv")
    }
    check(sum(n for k, n in periods.values()) == 32200, "register size")
    check(
        periods["jan8to10"]
        == (result("cross_jan_paired")[1], result("cross_jan_all")[1]),
        "name comparison",
    )
    print("\nThree-field correspondences in both editions")
    for name, (n, total) in periods.items():
        print(f"{name:31} {n}/{total}")
    freq = {int(k): int(v) for k, v in read("windows.csv")}
    check(
        sum(freq.values()) == 1333 and max(freq) == result("max_under50_u50")[0],
        "comparison windows",
    )
    print(
        f"\nOther three-day windows    {sum(freq.values())}    maximum qualifying under 50    {max(freq)}"
    )
    for name, digest in DIGESTS.items():
        data = (FOLDER / name).read_bytes().replace(b"\r\n", b"\n")
        check(hashlib.sha256(data).hexdigest() == digest, "file changed " + name)
    print(
        "Aggregate checks passed. Source extraction and matching require protected records."
    )


if __name__ == "__main__":
    TABLE = load()
    main()

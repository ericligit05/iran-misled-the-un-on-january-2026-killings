"""Check the published annual row, with optional verification against three SCI editions."""

import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
EDITIONS = {
    "summer1404": "08663872a9d5dae53783baa003bf2a8c0ddcf7b7f3fc35a101a59c9abd5c102f",
    "autumn1404": "39ede33a0147d6154a8a87d344b3f7dccd74972aace5e643521f706d19cbd477",
    "spring1405": "10dac9d9e273bbffd5bacdb799447185415b45ef8c00e4f8f6d271912fefd89f",
}
SEASONS = ("بهار", "تابستان", "پاییز", "زمستان")


def require(condition, description):
    if not condition:
        raise ValueError(description)


def numeric_rows(pdf, page):
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-f", str(page), "-l", str(page), str(pdf), "-"],
        encoding="utf-8",
    )
    for line in text.splitlines():
        values = [int(v) for v in re.findall("[0-9]+", line)]
        if len(values) >= 8 and values[-1] in (1404, 1405):
            season = next((name for name in SEASONS if name in line), None)
            yield values[-1], season, values[:-1]


def check_sources(folder, expected):
    files = {name: folder / (name + ".pdf") for name in EDITIONS}
    for name, path in files.items():
        require(hashlib.sha256(path.read_bytes()).hexdigest() == EDITIONS[name], path.name)
    rows = []
    pdf = files["spring1405"]
    for page in (84, 85, 86):
        for year, season, values in numeric_rows(pdf, page):
            if year == 1404 and not season:
                rows.append(values)
    require([len(r) for r in rows] == [10, 9, 9, 9, 7], "Annual row layout")
    require(rows[0].pop() == 54493, "Annual total")
    other = rows[-1].pop(0)
    # Poppler returns female, male, total and the heading groups in reverse order.
    observed = []
    for r in rows:
        while r:
            observed.append((r.pop(), r.pop(), r.pop()))
    observed.append((other, None, None))
    require(observed == expected, "Cause or sex breakdown")
    # The upper panel has the all-cause column. The lower panel does not.
    for edition, page in (("summer1404", 85), ("autumn1404", 84), ("spring1405", 84)):
        values = {(y, s): r[5] for y, s, r in numeric_rows(files[edition], page)
                  if s and len(r) == 10}
        if edition == "spring1405":
            require([values[1404, s] for s in SEASONS] == [249, 249, 261, 218],
                    "Annual edition's seasonal rows")
            require(values[1405, SEASONS[0]] == 299, "Following spring")
        else:
            require([values[1404, s] for s in SEASONS[:2]] == [249, 261], edition)
    print("Reproduced all 15 annual causes and the quarter comparisons from the PDFs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="Folder containing the three SCI reports")
    args = parser.parse_args()
    with (ROOT / "annual.csv").open(encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    counts = [tuple(int(x) if x else None for x in row[3:]) for row in rows]
    require(len(counts) == 15 and sum(t for t, _, _ in counts) == 54493, "Annual causes")
    require(all(t == m + f for t, m, f in counts[:-1]), "Male and female columns")
    require(rows[1][2] == "Cold weapons" and counts[1] == (991, 872, 119), "Cold weapons")
    require(rows[-1][2] == "Other" and counts[-1] == (17220, None, None), "Other")
    if args.sources:
        check_sources(args.sources, counts)
    else:
        print("Checked the transcribed annual totals only. Use --sources to extract the PDFs.")
    for amount in (991, 991 - 249, 991 - 249 + 299):
        print(f"Available under this assumption {amount:,} / difference from 1,100 {1100-amount:,}")


if __name__ == "__main__":
    main()

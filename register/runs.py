"""Reconstruct both strips in the figure from the two preserved editions."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
import csv
import sys
from pathlib import Path

import xlrd

WIDTH = 103


def numbers(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected version of " + path.name)
    sheet = xlrd.open_workbook(file_contents=path.read_bytes()).sheet_by_index(0)
    values = [str(x)[-6:] for x in sheet.col_values(sheet.ncols - 1, 1)]
    if any(len(x) != 6 or not x.isascii() or not x.isdigit() for x in values):
        raise ValueError("Check the national ID field")
    return [int(x) for x in values]


def consecutive_lengths(values):
    """Lengths of maximal sequences of distinct numbers, in numerical order."""
    sizes = []
    previous = None
    for number in sorted(set(values)):
        if previous is None or number != previous + 1:
            sizes.append(0)
        sizes[-1] += 1
        previous = number
    return sizes


def densest(endings):
    # Any occupied interval can start at its first occupied value.
    a = sorted(set(endings))
    counts = [bisect_right(a, x + WIDTH - 1) - i for i, x in enumerate(a)]
    largest = max(counts)
    i = counts.index(largest)
    offsets = [x - a[i] for x in a[i:i + largest]]
    return dict(distinct=len(a), maximum=largest, ties=counts.count(largest),
                occupied=offsets, longest_consecutive=max(consecutive_lengths(a)))


def measure(d):
    with (d / "MANIFEST.csv").open(encoding="utf-8-sig") as f:
        hashes = {row["relative_path"]: row["sha256"] for row in csv.DictReader(f)}
    sets = []
    for filename in ("first.xls", "revised.xls"):
        name = "originals/national/" + filename
        sets.append(numbers(d / name, hashes[name]))
    before, after = sets
    new = sorted(set(after) - set(before))
    old_in_range = sum(new[0] <= i <= new[-1] for i in set(before))
    index = [i for i, v in enumerate(after, 2) if v in set(new)]
    steps = Counter(b-a for a, b in zip(new, new[1:]))
    result = dict(width=new[-1]-new[0]+1, first=densest(before),
                  revised=densest(after), new=len(new),
                  first_in_revised_interval=old_in_range,
                  consecutive_rows=(index == list(range(1661, 1758))
                                    and [after[i-2] for i in index] == new),
                  new_consecutive_lengths=consecutive_lengths(new),
                  steps={str(k): v for k, v in sorted(steps.items())})
    if result["width"] != WIDTH or result["revised"]["occupied"] != [v-new[0] for v in new]:
        raise ValueError("The revised maximum differs from the new interval.")
    return result


if __name__ == "__main__":
    calculation = measure(Path(sys.argv[1]))
    print(json.dumps(calculation, ensure_ascii=False, sort_keys=True, separators=(",", ":")))

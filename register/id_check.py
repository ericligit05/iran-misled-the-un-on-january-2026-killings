"""Recompute county comparisons and the four-digit test. Writes only totals."""
import argparse
import csv
from collections import Counter
from pathlib import Path
import unicodedata
import hashlib
import json

def name(value):
    value = value.replace("ي", "ی").replace("ك", "ک")
    return "".join(c for c in value if not c.isspace() and unicodedata.category(c) != "Cf")

def national(path, digest):
    import xlrd
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected edition for {path.name}")
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    for row in range(1, sheet.nrows):
        first, last, father, ending = sheet.row_values(row)[-4:]
        if len(ending) != 10 or not ending.startswith("0000") or not ending.isdecimal():
            raise ValueError(f"Unexpected identifier in row {row + 1}")
        yield name(first + last), name(father), ending[-6:]

def longest_sequence(endings):
    """Find the unique longest sequence of consecutive new six-digit endings."""
    sequences = []
    for value in sorted(endings):
        if not sequences or int(value) != int(sequences[-1][-1]) + 1:
            sequences.append([])
        sequences[-1].append(value)
    if not sequences:
        raise ValueError("No new endings")
    longest = max(sequences, key=len)
    if sum(len(s) == len(longest) for s in sequences) != 1:
        raise ValueError("No unique longest sequence")
    return set(longest)

def compute(directory):
    folder = directory / "originals" / "national"
    before = list(national(folder / "first.xls", "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e"))
    after = list(national(folder / "revised.xls", "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78"))
    old = {s for _, _, s in before}
    new = {s for _, _, s in after} - old
    with (directory / "local_rows.csv").open(encoding="utf-8-sig") as stream:
        county = list(csv.DictReader(stream))
    groups = {"new": [], "retained": []}
    longest = longest_sequence(new)
    second = longest_sequence(new - longest)
    both = longest | second
    if min(second) <= max(longest) or int(min(second)) - int(max(longest)) != 2:
        raise ValueError("Unexpected interval between the two largest groups")
    counties = Counter()
    in_sequence = []
    used = set()
    for entry in county:
        full, parent = name(entry["full_name"]), name(entry["father"])
        width = int(entry["digits_used"])
        if not width:
            continue
        # Neither the local ending nor its agreement is used to select among candidates.
        candidates = [(i, s) for i, (a, p, s) in enumerate(after)
                      if full == a and (not parent or parent == p)]
        if len(candidates) != 1:
            continue
        i, suffix = candidates[0]
        if i in used:
            raise ValueError("Review duplicate national row")
        used.add(i)
        group = groups["new" if suffix in new else "retained"]
        local, national_digits = entry["printed"][-width:], suffix[-width:]
        if width not in (5, 6) or len(local) != width or not local.isdecimal():
            raise ValueError("Unexpected local identifier width or characters")
        group.append((entry["county"], local, national_digits))
        if suffix in both:
            counties[entry["county"]] += 1
        if suffix in longest:
            in_sequence.append((local, national_digits))
    counts = Counter(s[-4:] for _, _, s in after)
    answer = {"county_rows": len(county), "rows_with_digits": sum(int(r['digits_used']) > 0 for r in county),
              "shared_last_four_rows": sum(v for v in counts.values() if v > 1),
              "shared_last_four_endings": sum(v > 1 for v in counts.values()),
              "distinct_name_plus_four": len({(a, s[-4:]) for a, _, s in after})}
    for label, records in groups.items():
        answer[label] = {
            "rows": len(records),
            "agreements": sum(x == y for _, x, y in records),
            "agree_last_four": sum(x[-4:] == y[-4:] for _, x, y in records),
            "mismatches_at_least_five": sum(sum(a != b for a, b in zip(x, y)) >= 5 for _, x, y in records),
            "unique_last_four_other_name": sum(x[-4:] != y[-4:] and counts[x[-4:]] == 1 for _, x, y in records),
            "absent_last_four": sum(counts[x[-4:]] == 0 for _, x, _ in records),
            "shared_last_four": sum(counts[x[-4:]] > 1 for _, x, _ in records),
            "rasht": sum(c == "Rasht" for c, _, _ in records),
            "rasht_agreements": sum(c == "Rasht" and x == y for c, x, y in records),
        }
    answer["longest_new_sequence"] = {
        "endings": len(longest),
        "rows_checked": len(in_sequence),
        "six_digits_available": sum(len(x) == 6 for x, _ in in_sequence),
        "five_digits_available": sum(len(x) == 5 for x, _ in in_sequence),
        "agreements": sum(x == y for x, y in in_sequence),
        "mismatches_at_least_five": sum(
            sum(a != b for a, b in zip(x, y)) >= 5 for x, y in in_sequence
        ),
    }
    answer["two_longest_sequences"] = {
        "sizes": [len(longest), len(second)],
        "endings": len(both),
        "rows_checked": sum(counties.values()),
        "by_county": dict(sorted(counties.items())),
    }
    return answer

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(compute(parser.parse_args().directory), indent=2))

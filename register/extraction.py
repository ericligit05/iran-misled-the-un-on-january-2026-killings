"""Test whether a different choice of digits explains the 97 new numbers.

Supply the protected register directory. Only aggregate counts are printed.
The comparison does not output any names, ID digits, row numbers or rankings.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from id_check import name as minimal
from reconcile import check_digit, digits, national, normalize, read, require


def inputs(root):
    files = {
        "originals/national/first.xls": "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e",
        "originals/national/revised.xls": "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78",
        "local_rows.csv": "7b4bf45dd4d5e3dc026bfc0205c0e840c26e2150afb86930325961ec729c9e7c",
    }
    for path, expected in files.items():
        require(sha256((root/path).read_bytes()).hexdigest() == expected, "Wrong input version: " + path)
    return (national(root / "originals/national/first.xls"),
            national(root / "originals/national/revised.xls"), read(root / "local_rows.csv"))


def selection(source, target):
    # No pairing assumption. Keep every selection in order, and its reverse.
    contiguous = set()
    ordered = set()
    for code in source:
        for offset in range(5):
            s = code[offset:offset+6]
            contiguous.update((s, s[::-1]))
        for chars in combinations(code, 6):
            s = "".join(chars)
            ordered.update((s, s[::-1]))
    require(contiguous <= ordered, "Lost a contiguous selection")
    return {
        "contiguous_selections": len(contiguous),
        "contiguous_hits": len(contiguous & target),
        "ordered_selections": len(ordered),
        "ordered_hits": len(ordered & target),
    }


def compare(pairs):
    return {
        "matched_names": len(pairs),
        "same_ending": sum(local[-6:] == national for local, national in pairs),
        "cannot_rearrange": sum(bool(Counter(national) - Counter(local)) for local, national in pairs),
        "missing_nonzero_digit": sum(bool(set(national) - set(local) - {"0"}) for local, national in pairs),
    }


def complete(row):
    return bool(normalize(row["given"]) and normalize(row["surname"]) and row["parent"])


def quality(records, revised, added):
    # Repeat the primary selection first. Log every exclusion, including agreements.
    counts = Counter(minimal(t["full_name"]) for t in records)
    numbers = Counter(t["printed"] for t in records)
    out = defaultdict(Counter)
    used = set()
    for record in records:
        width = int(record["digits_used"])
        if not width:
            continue
        n = minimal(record["full_name"])
        p = minimal(record["father"])
        options = [row for row in revised if n == minimal(row["given"] + row["surname"])
                   and (not p or p == minimal(row["father"]))]
        if len(options) != 1:
            continue
        row = options[0]
        require(row["row"] not in used, "Duplicate national comparison")
        used.add(row["row"])
        code = record["printed"]
        if len(code) != 10 or width != 6 or record["county"] == "Shaft":
            key = "partial"
        elif not check_digit(code):
            key = "failed_check_digit"
        elif counts[n] != 1 or numbers[code] != 1:
            key = "repeated"
        elif not complete(row):
            key = "incomplete_name_fields"
        else:
            key = "complete"
        group = "new" if row["suffix"] in added else "retained"
        agrees = code[-width:] == row["suffix"][-width:]
        out[key][group + "_pairs"] += 1
        out[key][group + "_agreements"] += int(agrees)
    return {k: {u + "_" + f: c[u + "_" + f]
                for u in ("retained", "new") for f in ("pairs", "agreements")}
            for k, c in out.items()}


def measure(root):
    original, revised, records = inputs(root)
    before = {t["suffix"] for t in original}
    added = {t["suffix"] for t in revised} - before
    by_name = defaultdict(list)
    for t in revised:
        by_name[t["name"]].append(t)
    # Some local publishers masked their numbers. Never treat the mask as known digits.
    full = [r for r in records if len(r["printed"]) == 10 and int(r["digits_used"]) == 6
            and r["county"] != "Shaft"]
    require(all(not r["father"] and r["printed"] == digits(r["printed"]) for r in full),
            "Revisit field selection")
    valid = [r for r in full if check_digit(r["printed"])]
    rasht = [r for r in records if r["county"] == "Rasht"]
    names = Counter(normalize(r["full_name"]) for r in rasht)
    codes = Counter(r["printed"] for r in rasht)
    out = {
        "new_values": len(added),
        "incomplete_name_rows": sum(not complete(t) for t in revised),
        "new_incomplete_name_rows": sum(not complete(t) and t["suffix"] in added for t in revised),
        "quality": quality(records, revised, added),
        "full_fields": len(full),
        "check_digit_passes": len(valid),
        **selection([r["printed"] for r in full], added),
    }
    groups = defaultdict(list)
    for local in valid:
        name, code = normalize(local["full_name"]), local["printed"]
        if len(by_name[name]) != 1:
            continue
        row = by_name[name][0]
        published = row["suffix"]
        category = "new" if published in added else "retained"
        groups["all_" + category].append((code, published))
        if local["county"] == "Rasht" and names[name] == codes[code] == 1:
            groups["rasht_" + category].append((code, published))
            if complete(row):
                groups["rasht_complete_" + category].append((code, published))
    for key, pairs in groups.items():
        out[key] = compare(pairs)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", type=Path)
    result = measure(parser.parse_args().register)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))

"""Aggregate checks. Inputs are two masked workbooks and two existing adjudication tables.
Run with the path to the protected register directory. Never opens the local transcriptions,
images or full national identifiers. Prints only aggregate counts. Requires xlrd 2.0.2.
"""

import argparse
import csv
import hashlib
import itertools
import json
import re
from collections import Counter
from pathlib import Path

import xlrd

hashes = {
    "originals/national/first.xls": "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e",
    "originals/national/revised.xls": "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78",
    "results/cases.csv": "a5193849b439d30ab8e4c306678bf491ad61372d5732c83b3fe6a27480226582",
    "results/blind.csv": "9ac2cebcba5e6fe0a487bd5e0f2aae69f6f74bc0895b49175459a89189550f85",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    require(
        sh.cell_value(0, sh.ncols - 1) == "شش رقم آخر کد ملی", "Unrecognized heading"
    )
    col = sh.col_values(sh.ncols - 1, start_rowx=1)
    require(
        all(isinstance(x, str) and re.fullmatch("0000[0-9]{6}", x) for x in col),
        "Expected literal mask on every row",
    )
    return [x[-6:] for x in col]


def profile(values):
    counts = Counter(v[:-1] for v in values)
    return {
        "unique_endings": len(values),
        "stems": len(counts),
        "frequency_of_stem_counts": dict(Counter(counts.values())),
        "largest_occupancy": max(counts.values()),
    }


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def pairs(base, rev, added, require_father=False):
    # Use a fixed published comparison. Do not select, break ties or revise links with the digits.
    selected = [
        line for line in rows(base / "results/blind.csv") if line["test"] == "minimal"
    ]
    keys = {t["key"] for t in selected}
    require(len(keys) == len(selected) == 85, "Unexpected control set")
    lookup = {
        r["key"]: r["local_ending"]
        for r in rows(base / "results/cases.csv")
        if r["key"] in keys
    }
    require(len(lookup) == 85, "Missing masked endings")
    result = {"new": [], "retained": []}
    for t in selected:
        if require_father and t["father_supplied"] != "True":
            continue
        s = lookup[t["key"]]
        require(
            re.fullmatch("[0-9]{5,6}", s) and len(s) == int(t["compared"]),
            "Expected only masked endings",
        )
        national = rev[int(t["revised_row"]) - 2]
        require(
            (national in added) == (t["group"] == "new"), "Batch membership changed"
        )
        m = sum(a != b for a, b in zip(s, national[-len(s) :]))
        require(m == int(t["differing"]), "Recheck paired comparison")
        result[t["group"]].append((s, national))
    return result


def maximum_window(values, width, modulus):
    # Any occupied interval can be shifted to begin at its first occupied point.
    return max(sum((b - a) % modulus < width for b in values) for a in values)


def shift_bound(left, right, modulus):
    # Every equality for a shared shift contributes to the same difference bucket.
    # Repeated values can loosen this upper bound. No shift itself is reported.
    freq = Counter((int(b) - int(a)) % modulus for a in left for b in right)
    return {
        "pairs": len(left) * len(right),
        "distinct_differences": len(freq),
        "largest_bucket": max(freq.values()),
    }


def anywhere(links, edition, common_width=False):
    # A duplicated local ending can match the same national row twice on a
    # membership test. A maximum bipartite matching uses each national row once.
    needles = [x[-5:] if common_width else x for x, _ in links]
    choices = [[i for i, z in enumerate(edition) if z.endswith(t)] for t in needles]
    matched = {}

    def route(j, seen):
        for i in choices[j]:
            if i in seen:
                continue
            seen.add(i)
            if i not in matched or route(matched[i], seen):
                matched[i] = j
                return True
        return False

    for j in range(len(needles)):
        route(j, set())
    return {
        "record_hits": sum(bool(t) for t in choices),
        "distinct_found": len({t for t, opt in zip(needles, choices) if opt}),
        "max_one_to_one": len(matched),
    }


def metrics(paired, first, rev, added):
    links = [(x[-5:], y[-5:]) for x, y in paired]
    local = [s for s, _ in links]
    return {
        "pairs": len(links),
        "same_row_supported_width": sum(y.endswith(x) for x, y in paired),
        "local_widths": dict(Counter(len(x) for x, y in paired)),
        "first_at_supported_width": anywhere(paired, first),
        "revision_at_supported_width": anywhere(paired, rev),
        "revision_at_five": anywhere(paired, rev, True),
        "distinct_local_five": len(set(local)),
        "same_row_last_five": sum(x == y for x, y in links),
        "any_first_last_five": sum(x in {v[-5:] for v in first} for x in local),
        "any_revised_last_five": sum(x in {v[-5:] for v in rev} for x in local),
        "any_block_last_five": sum(x in {v[-5:] for v in added} for x in local),
        "any_block_last_three": sum(x[-3:] in {v[-3:] for v in added} for x in local),
        "same_row_without_final": sum(x[:-1] == y[:-1] for x, y in links),
        "any_block_without_final": sum(
            x[:-1] in {v[-5:-1] for v in added} for x in local
        ),
        "any_block_rearranged": sum(
            any(sorted(x) == sorted(y[-5:]) for y in added) for x in local
        ),
        "min_mismatches_to_any_block": dict(
            Counter(
                min(sum(a != b for a, b in zip(x, y[-5:])) for y in added)
                for x in local
            )
        ),
    }


def run(root):
    for name, digest in hashes.items():
        require(
            hashlib.sha256((root / name).read_bytes()).hexdigest() == digest,
            "Unexpected input " + name,
        )
    first = read(root / "originals/national/first.xls")
    rev = read(root / "originals/national/revised.xls")
    old = set(first)
    new = set(rev) - old
    ret = set(rev) & old
    require(
        (len(first), len(old), len(ret), len(new), len(rev))
        == (2985, 2953, 2941, 97, 3038),
        "Unexpected edition sizes",
    )
    require(rev == sorted(set(rev)), "Unexpected sort or duplicate")
    ordered = sorted(int(x) for x in new)
    anchor = int(first[-1])
    rel = [i - anchor for i in ordered]
    diffs = Counter(v - u for u, v in itertools.pairwise(ordered))
    ranks = Counter(v - j for j, v in enumerate(rel, 1))
    # This histogram only measures the best *uninterrupted* unit sequence.
    width = max(rel) - min(rel) + 1
    span = range(min(ordered), max(ordered) + 1)
    bodies = profile(new)
    require(width == 103 and bodies["stems"] == 12, "Unexpected span or bodies")
    got = pairs(root, rev, new)
    require([len(got[k]) for k in ["new", "retained"]] == [15, 70], "Wrong groups")
    local = [a[-5:] for a, _ in got["new"]]
    block = [b[-5:] for b in new]
    require(
        len(set(local)) == 15 and len(set(block)) == 97,
        "Expected distinct five-digit values",
    )
    dif = shift_bound(local, block, 100000)
    stemwidth = max(int(y[:-1]) for y in block) - min(int(y[:-1]) for y in block) + 1
    body_max = maximum_window([int(x[:-1]) for x in local], stemwidth, 10000)
    scheme = Counter()
    for permutation in itertools.permutations(range(5)):
        trial = ["".join(a[i] for i in permutation) for a in local]
        scheme[shift_bound(trial, block, 100000)["largest_bucket"]] += 1
    return {
        "masked_profile": {
            "first_distinct": profile(old),
            "retained": profile(ret),
            "new": bodies,
        },
        "series": {
            "span": width,
            "distinct_steps": dict(diffs),
            "exact_if_continue_last_row_by_one": ranks[0],
            "best_unbroken_unit_run_fits": max(ranks.values()),
            "nearest_prior_is_first_final": max(
                int(x) for x in old if int(x) < min(ordered)
            )
            == anchor,
            "unused_slots_after_anchor": max(rel) - len(new),
            "possible_final_ones": sum(x % 10 == 1 for x in span),
            "actual_final_ones": sum(x % 10 == 1 for x in ordered),
        },
        "masked_matches": {
            g: metrics(links, first, rev, new) for g, links in got.items()
        },
        "matching_positions_in_new_pairs": dict(Counter(
            sum(a == b for a, b in zip(local, national[-len(local):]))
            for local, national in got["new"]
        )),
        "supplied_father_subset": {
            g: {
                "n": len(data),
                "same_row_all_available": sum(y.endswith(x) for x, y in data),
                "same_row_last_five": sum(x[-5:] == y[-5:] for x, y in data),
                "any_revised_last_five": sum(
                    x[-5:] in {v[-5:] for v in rev} for x, y in data
                ),
            }
            for g, data in pairs(root, rev, new, True).items()
        },
        "six_digit_strings_with_leading_zero_among_new": sum(
            v.startswith("0") for v in new
        ),
        "adjustment_test": {
            "shared_shift_and_any_row": dif,
            "most_local_in_circular_span": maximum_window(
                [int(s) for s in local], width, 100000
            ),
            "visible_width_after_drop_final": stemwidth,
            "most_local_after_drop_final_in_circular_span": body_max,
            "position_permutations_by_largest_shift_bucket": dict(scheme),
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("register", type=Path)
    print(
        json.dumps(
            run(p.parse_args().register), ensure_ascii=False, indent=2, sort_keys=True
        )
    )

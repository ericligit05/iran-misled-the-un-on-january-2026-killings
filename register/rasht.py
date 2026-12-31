"""Test all Rasht entries against the two workbooks. Output contains counts only."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from reconcile import check_digit, national, normalize, read, require


def order_counts(matches, label):
    """Count disagreements in relative order, releasing no ranks or identifiers."""
    national_rows = sorted(matches, key=lambda pair: pair[1]["row"])
    require(len({item["row"] for _, item in matches}) == len(matches), "Repeated national row")
    codes = [local["printed"] for local, _ in national_rows]
    require(len(set(codes)) == len(codes), "Repeated local ID")
    counts = {}
    for field, values in (
        ("full_id", codes),
        ("last_six", [code[-6:] for code in codes]),
        ("sheet", [int(local["item"]) for local, _ in national_rows]),
    ):
        # Each ID has ten digits, so lexical comparison preserves leading zeroes.
        require(len(set(values)) == len(matches), "Tied values in " + field)
        counts[label + "_" + field + "_reversals"] = sum(
            a > b for a, b in combinations(values, 2)
        )
    # Could a second sort within groups explain the full-ID order?
    grouped = [(a, b) for a, b in combinations(codes, 2) if a[:3] == b[:3]]
    counts[label + "_same_prefix_pairs"] = len(grouped)
    counts[label + "_within_prefix_reversals"] = sum(a[-6:] > b[-6:] for a, b in grouped)
    n = len(matches)
    counts[label + "_comparisons"] = n * (n - 1) // 2
    return counts


def compare_matched(eligible, first, revised, unmatched):
    """Match each eligible local name before opening the ID comparison."""
    old = defaultdict(set)
    new = defaultdict(list)
    for row in first:
        old[row["name"]].add(row["suffix"])
    for row in revised:
        new[row["name"]].append(row)
    pairs = [(row, new[name][0]) for row, name in eligible
             if len(new[name]) == 1]
    require(not {r["key"] for r, _ in pairs} & unmatched, "Overlapping comparisons")
    prior = {r["suffix"] for r in first}
    national_endings = prior | {r["suffix"] for r in revised}
    counts = Counter()
    exact = defaultdict(list)
    for row, entry in pairs:
        ending = entry["suffix"]
        name = normalize(row["full_name"])
        if ending in prior:
            require(ending in old[name], "Recheck the name for a retained ID ending")
            group = "retained"
        else:
            require(name not in old, "Recheck the earlier spelling for a new ID ending")
            group = "added"
        exact[group].append((row, entry))
        local = row["printed"][-6:]
        differences = sum(a != b for a, b in zip(local, ending))
        counts[group + "_pairs"] += 1
        counts[group + "_agreements"] += int(differences == 0)
        counts[group + "_local_ending_in_either_file"] += int(local in national_endings)
        if differences:
            counts[group + "_differ_in_" + str(differences)] += 1
    for label, matches in exact.items():
        counts.update(order_counts(matches, label))
    return counts, exact


def compare_variants(eligible, first, revised, set_aside, unmatched, exact):
    """Consider shorter and edited names without using an ID to choose a candidate."""
    from rapidfuzz.distance.Levenshtein import distance
    from rapidfuzz.fuzz import ratio

    names = [r["name"] for r in revised]
    eligible_names = {n for _, n in eligible}
    exact_indices = {i for i, s in enumerate(names) if s in eligible_names}
    frequency = Counter(names)
    links = []
    no_candidate = []
    counts = Counter(variants_no_candidate=0, variants_multiple_candidates=0)
    for local, n in eligible:
        if frequency[n]:
            counts["multiple_exact_names"] += int(frequency[n] > 1)
            continue
        hits = [i for i, s in enumerate(names)
                if (len(n) >= 8 and s.startswith(n))
                or (distance(n, s) <= 2 and ratio(n, s) >= 90)]
        if len(hits) == 1:
            links.append((local, hits[0]))
        elif hits:
            counts["variants_multiple_candidates"] += 1
        else:
            counts["variants_no_candidate"] += 1
            no_candidate.append(local)
    indices = {i for _, i in links}
    require(len(links) == len(indices) and not indices & exact_indices, "A national row is reused")

    prior = {r["suffix"] for r in first}
    added = set()
    variants = defaultdict(list)
    for row, i in links:
        ending = revised[i]["suffix"]
        group = "variants_retained" if ending in prior else "variants_added"
        counts[group + "_pairs"] += 1
        variants[group].append((row, revised[i]))
        counts[group + "_agreements"] += int(row["printed"][-6:] == ending)
        if ending not in prior:
            added.add(row["key"])
    require(added == set_aside, "Compare the name-only matches with the seven cases set aside")
    digits = {r["suffix"] for r in revised}
    absent = {r["key"] for r in no_candidate if r["printed"][-6:] not in digits}
    counts["variants_no_candidate_with_ending"] = len(no_candidate) - len(absent)
    require(absent == unmatched, "Review the unmatched Rasht names")
    for label in ("retained", "added"):
        extra = variants["variants_" + label]
        counts.update(order_counts(extra, "variants_" + label))
        counts.update(order_counts(exact[label] + extra, "combined_" + label))
    return counts


def measure(base):
    from rapidfuzz.distance.Levenshtein import distance

    roster = read(base / "local_rows.csv")
    municipal = [r for r in roster if r["county"] == "Rasht"]
    require(len(municipal) == 79, "Check local release")
    d = base / "originals" / "national"
    first, revised = national(d / "first.xls"), national(d / "revised.xls")
    name_counts = Counter(normalize(r["full_name"]) for r in municipal)
    id_counts = Counter(r["printed"] for r in municipal)
    names = {r["name"] for r in first + revised}
    endings = {r["suffix"] for r in first + revised}
    tails = {s[-4:] for s in endings}
    totals = Counter()
    # Independent of the full case assessment up to and including the strict subset.
    eligible = []
    selected = set()
    strict = set()
    for r in municipal:
        n = normalize(r["full_name"])
        code = r["printed"]
        if not (check_digit(code) and name_counts[n] == id_counts[code] == 1):
            continue
        eligible.append((r, n))
        totals["unique_name_and_valid_unique_number"] += 1
        if n in names or code[-6:] in endings:
            continue
        selected.add(r["key"])
        if code[-4:] in tails:
            continue
        if any(n.startswith(s) or s.startswith(n) or distance(n, s) < 5 for s in names):
            continue
        strict.add(r["key"])
    # The documented review screened variants and abbreviated forms separately.
    cases = [r for r in read(base / "results" / "cases.csv") if r["county"] == "Rasht"]
    require(len(cases) == len(municipal) and
            {r["key"] for r in municipal} == {r["key"] for r in cases},
            "Case review coverage")
    full = {r["key"] for r in cases if r["outcome"] == "unmatched" and r["unmatched_type"] == "full"}
    require(strict <= full <= selected, "Compare the case decisions with the independent screen")
    require(all(r["outcome"] == "revised_only" for r in cases if r["key"] in selected - full),
            "Check the seven alternative links")
    matched, exact = compare_matched(eligible, first, revised, selected)
    totals.update(matched)
    totals.update(compare_variants(eligible, first, revised, selected - full, full, exact))
    totals.update(dict(printed=len(municipal), no_exact_name_or_suffix=len(selected),
                       plausible_variants=len(selected - full), full_unmatched=len(full),
                       strict=len(strict)))
    totals.update(Counter("review_" + r["outcome"] for r in cases))
    return dict(sorted(totals.items()))


def verify_inputs(base):
    manifest = {r["relative_path"]: r["sha256"] for r in read(base / "MANIFEST.csv")}
    for p in ("local_rows.csv", "results/cases.csv", "originals/national/first.xls",
              "originals/national/revised.xls", "originals/local/rasht.html",
              "originals/local/rasht1.jpg", "originals/local/rasht2.jpg",
              "originals/local/rasht3.jpg"):
        require(sha256((base / p).read_bytes()).hexdigest() == manifest[p], "Check " + p)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", type=Path, help="Directory containing the restricted comparison")
    args = parser.parse_args()
    verify_inputs(args.register)
    print(json.dumps(measure(args.register), indent=2))


if __name__ == "__main__":
    main()

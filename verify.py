"""Verify the published edition and rerun its aggregate checks offline."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def verify_manifest(folder=ROOT):
    seen = set()
    for entry in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = entry.split("  ", 1)
        path = (folder / name).resolve()
        if (name in seen or not path.is_relative_to(folder) or not path.is_file()
                or path.relative_to(folder).as_posix() != name):
            raise ValueError(f"Missing, repeated or invalid file path: {name}")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed file: {path.relative_to(ROOT)}")
        seen.add(name)
    inventory = {p.relative_to(folder).as_posix() for p in folder.rglob("*")
                 if p.is_file() and p != folder / "SHA256SUMS"
                 and not any(s.startswith(".") or s == "__pycache__"
                             for s in p.relative_to(folder).parts[:-1])
                 and (p.name == ".gitattributes" or not p.name.startswith("."))}
    if seen != inventory:
        raise ValueError("Files outside the release manifest: " + ", ".join(sorted(inventory ^ seen)))
    if folder == ROOT:
        nested = [ROOT / name for name in sorted(seen) if Path(name).name == "SHA256SUMS"]
        for manifest in nested:
            verify_manifest(manifest.parent)
        print(f"Verified all {len(seen)} files and {len(nested)} nested manifests.", flush=True)


def cross_check():
    totals = json.loads((ROOT / "register/id-check.json").read_text(encoding="utf-8"))
    new, prior = totals["new"], totals["retained"]
    observed = (new["rows"], prior["rows"], new["agreements"], prior["agreements"],
                new["agree_last_four"], prior["agree_last_four"],
                new["unique_last_four_other_name"], new["mismatches_at_least_five"])
    if observed != (15, 70, 0, 64, 0, 66, 4, 15):
        raise ValueError("Check the county and four-digit comparisons")
    sequence = totals["longest_new_sequence"]
    if (sequence["endings"], sequence["rows_checked"], sequence["six_digits_available"],
            sequence["five_digits_available"], sequence["agreements"],
            sequence["mismatches_at_least_five"]) != (55, 12, 10, 2, 0, 12):
        raise ValueError("Review the county comparison for the 55 consecutive endings")
    both = totals["two_longest_sequences"]
    if (both["sizes"] != [55, 29] or both["endings"] != sum(both["sizes"])
            or both["rows_checked"] != new["rows"]
            or both["by_county"] != {"Rasht": 11, "Rudsar": 1, "Shaft": 3}):
        raise ValueError("Review the checks for the 84 endings in the two largest groups")
    for group in (new, prior):
        known = sum(group[field] for field in ("agree_last_four", "absent_last_four",
                                                "unique_last_four_other_name"))
        if known > group["rows"]:
            raise ValueError("Inconsistent number of four-digit matches")
    print("County pairs, agreements and four-digit counts agree with the exhibits.", flush=True)


def check_digit_selection():
    path = ROOT / "register"
    evidence = json.loads((path / "extraction.json").read_text(encoding="utf-8"))
    primary = json.loads((path / "id-check.json").read_text(encoding="utf-8"))
    rows = evidence["quality"]
    bins = {"partial": (25, 23, 4, 0), "failed_check_digit": (3, 1, 0, 0),
            "repeated": (2, 1, 0, 0), "incomplete_name_fields": (1, 0, 0, 0),
            "complete": (39, 39, 11, 0)}
    fields = ("retained_pairs", "retained_agreements", "new_pairs", "new_agreements")
    if set(rows) != set(bins) or any(tuple(rows[k][c] for c in fields) != v for k, v in bins.items()):
        raise ValueError("Recheck the local number exclusions")
    for group in ("new", "retained"):
        pairs = sum(v[group + "_pairs"] for v in rows.values())
        agrees = sum(v[group + "_agreements"] for v in rows.values())
        if (pairs, agrees) != (primary[group]["rows"], primary[group]["agreements"]):
            raise ValueError("Different selection in the two comparisons")
    if [evidence[k] for k in ("full_fields", "check_digit_passes", "new_values",
                              "contiguous_selections", "contiguous_hits", "ordered_selections",
                              "ordered_hits", "incomplete_name_rows", "new_incomplete_name_rows")
            ] != [111, 107, 97, 1092, 0, 31770, 0, 4, 0]:
        raise ValueError("Check the available ten-digit records or digit selections")
    expected = {"rasht_new": (11, 0, 10, 9), "rasht_retained": (22, 21, 1, 0),
                "rasht_complete_new": (11, 0, 10, 9), "rasht_complete_retained": (21, 21, 0, 0),
                "all_new": (11, 0, 10, 9), "all_retained": (42, 40, 2, 1)}
    for subset, values in expected.items():
        data = evidence[subset]
        keys = ("matched_names", "same_ending", "cannot_rearrange", "missing_nonzero_digit")
        observed = tuple(data[k] for k in keys)
        n, matched, cannot, absent = observed
        if observed != values or not 0 <= absent <= cannot <= n - matched:
            raise ValueError("Check the numbers permitting a rearrangement in " + subset)
    print("Digit selection totals agree with the 85 primary comparisons.", flush=True)


def check_opening():
    from collections import Counter
    figures = ROOT / "register"
    data = json.loads((figures / "strips.json").read_text(encoding="utf-8"))
    if (data["width"], data["new"], data["first_in_revised_interval"],
            data["consecutive_rows"]) != (103, 97, 0, True):
        raise ValueError("Review the extent of the revised sequence")
    for edition, size, total in [("first", 5, 2953), ("revised", 97, 3038)]:
        row = data[edition]
        positions = row["occupied"]
        if ((row["maximum"], row["ties"], row["distinct"]) != (size, 1, total)
                or positions != sorted(set(positions)) or len(positions) != size
                or positions[0] != 0 or positions[-1] >= data["width"]):
            raise ValueError("Review the positions in " + edition)
    # Recompute the labelled stretches of consecutive endings from the plotted positions.
    lengths = [1]
    for a, b in zip(positions, positions[1:]):
        if b == a + 1:
            lengths[-1] += 1
        else:
            lengths.append(1)
    if (lengths != data["new_consecutive_lengths"] or lengths != [2, 1, 10, 55, 29]
            or positions[-30] + 2 != positions[-29]
            or data["first"]["longest_consecutive"] != 2
            or data["revised"]["longest_consecutive"] != max(lengths)):
        raise ValueError("The consecutive ID endings do not agree with the figure")
    steps = Counter(str(b - a) for a, b in zip(positions, positions[1:]))
    if steps != data["steps"] or steps != {"1": 92, "2": 3, "4": 1}:
        raise ValueError("Unexpected spacing in the revised group")
    rasht = json.loads((figures / "rasht.json").read_text(encoding="utf-8"))
    if (rasht["printed"] != 79 or sum(v for k, v in rasht.items() if k.startswith("review_")) != 79
            or rasht["unique_name_and_valid_unique_number"] != 70
            or rasht["no_exact_name_or_suffix"] != 20 or rasht["plausible_variants"] != 7
            or rasht["full_unmatched"] != rasht["no_exact_name_or_suffix"] - rasht["plausible_variants"]
            or rasht["strict"] != 5 or rasht["review_unmatched"] != 15):
        raise ValueError("Check the Rasht counts")
    if ((rasht["retained_pairs"], rasht["retained_agreements"], rasht["retained_differ_in_1"])
            != (22, 21, 1) or rasht["retained_local_ending_in_either_file"] != 21
            or (rasht["added_pairs"], rasht["added_agreements"]) != (11, 0)
            or rasht["added_local_ending_in_either_file"] != 0
            or (rasht["added_differ_in_5"], rasht["added_differ_in_6"]) != (5, 6)):
        raise ValueError("Check the two groups of Rasht name matches")
    if ((rasht["variants_retained_pairs"], rasht["variants_retained_agreements"]) != (13, 13)
            or (rasht["variants_added_pairs"], rasht["variants_added_agreements"]) != (7, 0)
            or rasht["variants_added_pairs"] != rasht["plausible_variants"]
            or rasht["variants_no_candidate"] - rasht["variants_no_candidate_with_ending"]
            != rasht["full_unmatched"]
            or (rasht["multiple_exact_names"], rasht["variants_multiple_candidates"],
                rasht["variants_no_candidate"]) != (1, 0, 16)
            or sum(rasht[k] for k in ("retained_pairs", "added_pairs", "multiple_exact_names",
                                      "variants_retained_pairs", "variants_added_pairs",
                                      "variants_multiple_candidates", "variants_no_candidate"))
            != rasht["unique_name_and_valid_unique_number"]):
        raise ValueError("Check the wider Rasht spelling comparison")
    # Entry counts and order comparisons are separate units. Include comparisons
    # between the exact and spelling groups when checking the combined result.
    expected = {
        "added": (0, 16, 20),
        "retained": (127, 0, 122),
        "variants_added": (0, 13, 2),
        "variants_retained": (45, 0, 45),
        "combined_added": (0, 81, 77),
        "combined_retained": (323, 0, 337),
    }
    same_prefix = {
        "added": (16, 1), "retained": (32, 0),
        "variants_added": (1, 0), "variants_retained": (13, 0),
        "combined_added": (23, 2), "combined_retained": (98, 0),
    }
    for group, values in expected.items():
        if group.startswith("combined_"):
            kind = group.removeprefix("combined_")
            size = rasht[kind + "_pairs"] + rasht["variants_" + kind + "_pairs"]
        else:
            size = rasht[group + "_pairs"]
        comparisons = size * (size - 1) // 2
        if rasht[group + "_comparisons"] != comparisons:
            raise ValueError("Check the number of comparisons for " + group)
        observed = tuple(rasht[group + "_" + mode + "_reversals"]
                         for mode in ("full_id", "last_six", "sheet"))
        grouped = (rasht[group + "_same_prefix_pairs"], rasht[group + "_within_prefix_reversals"])
        if grouped != same_prefix[group] or grouped[0] > comparisons or grouped[1] > observed[1]:
            raise ValueError("Check the grouped Rasht comparison for " + group)
        if observed != values or any(n < 0 or n > comparisons for n in observed):
            raise ValueError("Check the Rasht ordering for " + group)
    print("Rasht subtotals, order comparisons and ID sequence spacing agree.", flush=True)


def main():
    verify_manifest()
    cross_check()
    check_opening()
    check_digit_selection()
    for name in ("register/reconcile.py", "children/verify.py", "classification/check.py",
                 "classification/forensics/check.py",
                 "broadcasts/check.py", "broadcasts/warnings/check.py", "broadcasts/recovery/check.py", "cemetery/verify.py"):
        script = ROOT / name
        subprocess.run([sys.executable, "-B", str(script)], cwd=script.parent, check=True)
    print("All offline checks passed.")


if __name__ == "__main__":
    main()

"""Compare an inferred surname order with two features of the saved XLS files.

Run offline with the original first and revised files. Only counts are printed.
Requires xlrd 2.0.2. The script does not sort or save any worksheet on disk.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
from struct import unpack_from

import xlrd
from xlrd.compdoc import CompDoc
from xlrd.formula import decompile_formula, FMLA_TYPE_COND_FMT

FIRST = {"093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e",
         "141c5b39ae51021ac379c879b1495e2ec0515ab0d620b15f519d923a75ab5bf3"}
LAST = {"5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78"}


def require(ok, what):
    if not ok:
        raise ValueError(what)


def records(stream):
    pos = 0
    while pos + 4 <= len(stream):
        tag, size = unpack_from("<HH", stream, pos)
        pos += 4
        if not size and not tag:
            break
        require(pos + size <= len(stream), "Truncated record")
        yield tag, stream[pos:pos + size]
        pos += size


def duplicate_checks(blob, book):
    """Read applied ranges, conditional formulas and the duplicate-values template."""
    rules = {}
    extensions = {}
    for tag, data in records(CompDoc(blob).get_named_stream("Workbook")):
        if tag == 0x01B0:  # CondFmt. Each group in these editions has a single rule.
            count, flags = unpack_from("<HH", data)
            number = flags >> 1
            require(count == 1 and number not in rules, "Unexpected conditional rules")
            n = unpack_from("<H", data, 12)[0]
            areas = [unpack_from("<4H", data, 14 + 8 * i) for i in range(n)]
            require(len(data) == 14 + 8 * n and n, "Invalid range list")
        elif tag == 0x01B1:  # CF
            size, second = unpack_from("<HH", data, 2)
            require(size and not second, "Unexpected formula lengths")
            expr = decompile_formula(book, data[-size:], size, FMLA_TYPE_COND_FMT,
                                     browx=areas[0][0], bcolx=areas[0][2])
            col = chr(65 + areas[0][2])
            ref = col + str(1 + areas[0][0])
            parts = []
            for first, last, left, right in areas:
                require(left == right == areas[0][2], "Unexpected conditional columns")
                span = f"${col}${first + 1}:${col}${last + 1}"
                parts.append(f"COUNTIF({span},{ref})")
            expected = f"AND({'+'.join(parts)}>1.0,NOT(ISBLANK({ref})))"
            require(expr == expected, "Expected duplicate check on these cells")
            rules[number] = areas
        elif tag == 0x087B:  # CFEx, extending the corresponding CF
            require(unpack_from("<I", data, 12)[0] == 0, "Unexpected rule extension")
            number_ext = unpack_from("<H", data, 16)[0]
            extensions[number_ext] = (data[21], data[24] & 1)
    require(extensions.keys() == rules.keys() and set(extensions.values()) == {(27, 1)},
            "Expected active duplicate-values rules")
    return list(rules.values())


def read(path, hashes):
    blob = path.read_bytes()
    require(sha256(blob).hexdigest() in hashes, "Unrecognized workbook")
    book = xlrd.open_workbook(file_contents=blob, formatting_info=True, on_demand=True)
    try:
        sheet = book.sheet_by_index(0)
        require(book.nsheets == 1 and sheet.row_values(0)[-4:] ==
                ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"], "Unexpected columns")
        rows = [tuple(sheet.row_values(i)[-4:]) for i in range(1, sheet.nrows)]
        formats = [tuple(sheet.cell_xf_index(i, c) for c in range(sheet.ncols - 4, sheet.ncols))
                   for i in range(1, sheet.nrows)]
        parents = [tuple(book.xf_list[x].parent_style_index for x in row) for row in formats]
        # Read alignment attributes rather than comparing file-specific format
        # indices across files. Test every data cell in the four common columns.
        def locate(attr, expected):
            return [(i, j) for i, row in enumerate(formats) for j, xf in enumerate(row)
                    if getattr(book.xf_list[xf].alignment, attr) == expected]

        shrink = locate("shrink_to_fit", 1)
        left = locate("text_direction", 1)
        n = 1 if sheet.ncols == 4 else 2
        require(len(shrink) == n and all(j == 1 for i, j in shrink) and
                [(i, 2) for i, j in shrink] == left,
                "Unexpected alignment in the surname or father's name column")
        special = {i for i, j in shrink}
        names = set(book.style_name_map)
        if sheet.ncols == 4:
            require(len(names) == 48 and "Normal 3" not in names, "Unexpected earlier styles")
        else:
            require(len(names) == 49 and book.style_name_map["Normal 3"] == (0, 57),
                    "Unexpected later styles")
        slots = {s: n for n, s in enumerate(book._sharedstrings)}
        require(len(slots) == len(book._sharedstrings), "Repeated shared string")
        return rows, formats, parents, slots, duplicate_checks(blob, book), names, special
    finally:
        book.release_resources()


def alphabets(names):
    """Enumerate every letter order compatible with adjacent surnames in the first file."""
    predecessors = {letter: set() for name in names for letter in name}
    for left, right in pairwise(names):
        for x, y in zip(left, right):
            if x != y:
                predecessors[y].add(x)
                break
        else:
            require(len(left) <= len(right), "Incompatible prefix order")

    def extend(done):
        if len(done) == len(predecessors):
            yield {letter: i for i, letter in enumerate(done)}
        for letter in sorted(predecessors.keys() - set(done)):
            if predecessors[letter].issubset(done):
                yield from extend(done + letter)

    yield from extend("")


def surname_orders(old, rows):
    names = [r[1].replace("\u200c", "") for r in old]
    for alphabet in alphabets(names):
        def key(name):
            return tuple(alphabet[x] for x in name.replace("\u200c", ""))
        require(sorted(names, key=key) == names, "First list order changed")
        # Stable sort leaves tied surnames in the revision's published number order.
        yield sorted(range(len(rows)), key=lambda i: key(rows[i][1]))


def isolate(rules, col, n):
    """Return data indices belonging to rules comparing just one cell to itself."""
    singles, coverage = set(), Counter()
    for areas in rules:
        for first, last, left, right in areas:
            if left <= col <= right:
                require(left == right, "Unexpected multi-column condition")
                coverage.update(range(max(1, first), min(n, last) + 1))
                if len(areas) == 1 and first == last:
                    singles.add(first - 1)  # drop the header
    require(coverage == Counter(range(1, n + 1)), "Check ID-column rule coverage")
    return singles


def evaluate(first, revised):
    old, _, _, _, initial_rules, old_styles, earlier = first
    rows, formats, parents, slots, rules, styles, special = revised
    require(styles == old_styles | {"Normal 3"}, "Style names changed")
    prior = {r[3] for r in old}
    additions = {i for i, row in enumerate(rows) if row[3] not in prior}
    require(len(additions) == 97 and sorted(set(r[3] for r in rows)) == [r[3] for r in rows],
            "Unexpected identifiers or order")
    uncommon = {i for i, parent in enumerate(parents) if parent == (57,) * 4}
    require(len(uncommon) == 95 and uncommon <= additions and
            all(parents[i] == (0,) * 4 for i in set(range(len(rows))) - uncommon),
            "Unexpected style distribution")
    exceptions = additions - uncommon
    singles = isolate(rules, 4, len(rows))
    require(len(singles) == 2 and not singles & additions, "Unexpected single-cell rules")

    # One-use strings give each item just one possible source cell. Include all
    # three name columns. Select the title plus a space before testing the order.
    freq = Counter(t for row in rows for t in row[:3])
    chosen = {t for t, n in freq.items() if n == 1 and "سید " in t}

    def stored_positions(order):
        return [slots[t] for i in order for t in rows[i][:3] if t in chosen]

    visible = stored_positions(range(len(rows)))
    target = sorted(visible)
    require(len(target) == 64 and visible != target, "Check text control")
    results = set()
    options = 0
    for order in surname_orders(old, rows):
        options += 1
        leading = [i for i in order if i in additions][:2]
        require(set(leading) == exceptions, "First additions and style exceptions differ")
        require({order.index(i) for i in leading} == singles, "Check positions differ")
        require(all(i > 0 and formats[order[i]] == formats[order[i - 1]] for i in singles),
                "Preceding formats differ")
        counts = Counter(formats[i] for i in order if i not in additions)
        matches = [counts[formats[i]] for i in leading]
        require(matches == [2939, 1], "Preceding format frequencies changed")
        previous = order[order.index(leading[1]) - 1]
        require(special == {previous, leading[1]} and previous not in additions and
                {old[i] for i in earlier} == {rows[previous]},
                "The alignment pair does not trace back to the same entry")
        require([j for j in range(4) if rows[previous][j] == rows[leading[1]][j]] == [1],
                "Only the surname should agree in the neighbouring rows")
        multiplicity = [sum(r[1] == rows[i][1] for r in rows) for i in leading]
        require(multiplicity == [1, 3], "Surname tie changed")
        require(stored_positions(order) == target, "Stored text order differs")
        results.add(tuple(order))
    require(options == 4 and len(results) == 1, "Check compatible letter orders")
    require(sum(any(t in chosen for t in r[:3]) for r in rows) == 56 and
            sum(any(t in chosen for t in rows[i][:3]) for i in additions) == 1,
            "Unexpected distribution of title strings")

    # Use only single-use text in different rows with exactly the same surname.
    # Both sets of ties involve old records with a unique ending in each edition.
    marks = {i: min(slots[t] for t in r[:3] if t in chosen)
             for i, r in enumerate(rows) if any(t in chosen for t in r[:3])}
    tied = [(i, j) for i, j in combinations(sorted(marks, key=marks.get), 2)
            if rows[i][1] == rows[j][1]]
    old_ids = [r[3] for r in old]
    tied_rows = {i for pair in tied for i in pair}
    require(all(old_ids.count(rows[i][3]) == 1 for i in tied_rows), "Non-unique prior ending")
    original = {i: old_ids.index(rows[i][3]) for i in tied_rows}
    reversals = sum(original[i] > original[j] for i, j in tied)
    require(sorted(Counter(rows[i][1] for i in tied_rows).values()) == [7, 8]
            and len(tied) == 49 and all(i < j for i, j in tied) and reversals == 33,
            "Unexpected order within surname groups")

    def below_father_check(checks, col, length):
        hits = [(a, b) for areas in checks for a, b, c, d in areas if c == d == col]
        require(len(hits) == 1 and hits[0][1] - hits[0][0] == 7, "Expected one eight-cell check")
        return length - hits[0][1]

    below = below_father_check(rules, 3, len(rows))
    require(below_father_check(initial_rules, 2, len(old)) == 0 and
            below == max(int(rows[i][3]) for i in additions) - int(old[-1][3]) == 104,
            "Distance changed")
    return {"letter_orders": options, "distinct_surname_orders": len(results),
            "added": len(additions), "distinct_style": len(uncommon),
            "first_additions_at_isolated_rules": len(singles),
            "same_format_as_preceding": len(exceptions),
            "retained_with_first_format": matches[0],
            "retained_with_second_format": matches[1],
            "unusual_alignments_before": len(earlier),
            "unusual_alignments_after": len(special),
            "title_strings_used_once": len(target),
            "correct_positions_by_surname": len(target),
            "correct_positions_as_printed": sum(x == y for x, y in zip(visible, target)),
            "tied_pairs": len(tied),
            "tied_pairs_reversed_from_first": reversals,
            "rows_below_father_check": below}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("revised", type=Path)
    args = parser.parse_args()
    for key, value in evaluate(read(args.first, FIRST), read(args.revised, LAST)).items():
        print(key, value, sep="\t")

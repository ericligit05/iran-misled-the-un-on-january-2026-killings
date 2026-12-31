"""Check which repeated names and ID endings survived. Print only totals."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

import xlrd
from xlrd import formula
from xlrd.compdoc import CompDoc

from id_check import name
from reconcile import FIRST_SHA, SECOND_SHA, national, normalize, require


def read(path, expected):
    require(sha256(path.read_bytes()).hexdigest() in expected, "Unexpected workbook edition")
    return [(r["given"], r["surname"], r["father"], r["suffix"]) for r in national(path)]


def groups(rows, key):
    grouped = defaultdict(list)
    for row in rows:
        grouped[key(row)].append(row)
    return [g for g in grouped.values() if len(g) > 1]


def standard(row, fold):
    return tuple(fold(value) for value in row[:3]) + (row[-1],)


def records(path):
    """Read the BIFF8 records without opening or rewriting the file in Excel."""
    data = CompDoc(path.read_bytes()).get_named_stream("Workbook")
    offset = 0
    while offset + 4 <= len(data):
        kind, size = unpack_from("<HH", data, offset)
        if kind == size == 0:
            break
        offset += 4
        require(offset + size <= len(data), "Truncated record")
        yield kind, data[offset:offset + size]
        offset += size


def id_rules(path):
    """Verify the range and formula of each saved duplicate check on the ID field."""
    book = xlrd.open_workbook(str(path))
    id_column = book.sheet_by_index(0).ncols - 1
    column = chr(65 + id_column)
    rules = []
    stream = iter(records(path))
    for kind, data in stream:
        require(kind != 0x0879, "Review additional CondFmt12 rules")
        if kind != 0x01B0:  # CondFmt
            continue
        top, _, left, right = unpack_from("<4H", data, 4)
        if not left <= id_column <= right:
            continue
        require(left == right and unpack_from("<H", data)[0] == 1, "Unexpected rule scope")
        count = unpack_from("<H", data, 12)[0]
        spans = []
        for j in range(count):
            start, end, c1, c2 = unpack_from("<4H", data, 14 + 8*j)
            require(c1 == c2 == id_column, "Unexpected column")
            spans.append((start + 1, end + 1))
        kind, body = next(stream)
        require(kind == 0x01B1 and body[0] == 2, "Expected a CF expression")
        length, second = unpack_from("<HH", body, 2)
        require(length > 0 and not second, "Unexpected second expression")
        expression = formula.decompile_formula(
            book, body[-length:], length, formula.FMLA_TYPE_COND_FMT,
            browx=top, bcolx=id_column,
        )
        cell = f"{column}{top + 1}"
        totals = "+".join(f"COUNTIF(${column}${lo}:${column}${hi},{cell})"
                          for lo, hi in spans)
        require(expression == f"AND({totals}>1.0,NOT(ISBLANK({cell})))",
                "The formula does not test for duplicates over the specified ranges")
        rules.append(spans)
    return rules


def apply(rows, rules):
    # Preserve the worksheet row numbers, including the one-row heading.
    values = {i: r[3] for i, r in enumerate(rows, 2)}
    selected = set()
    covered = set()
    for spans in rules:
        cells = {i for i in values if any(lo <= i <= hi for lo, hi in spans)}
        require(not covered.intersection(cells), "Overlapping rules")
        covered.update(cells)
        frequency = Counter(values[i] for i in cells)
        selected.update(i for i in cells if frequency[values[i]] > 1)
    require(covered == set(values), "Uncovered data cell")
    return {values[i] for i in selected}, len(selected)


def compare(original, revision, fold):
    # Select both groups from the earlier workbook alone. Require three populated fields.
    first = [standard(r, fold) for r in original]
    complete = [r for r in first if all(r[:3])]
    names = groups(complete, lambda r: r[:2])
    endings = groups(complete, lambda r: r[3])
    namesakes = [g for g in names if len({r[3] for r in g}) > 1]
    conflicts = [g for g in endings if len({r[:2] for r in g}) > 1]
    both = groups(complete, lambda r: (r[:2], r[3]))
    require(len(names) == len(namesakes) + len(both) and
            len(endings) == len(conflicts) + len(both), "Groups overlap, review required")
    require(all(len({r[2] for r in g}) == len(g) for g in namesakes + conflicts),
            "Father fields do not distinguish the rows")
    require(all(len({r[3] for r in g}) == len(g) for g in namesakes),
            "A repeated name group has repeated endings")
    require(all(len(g) == 2 and g[0][0] != g[1][0] and g[0][1] != g[1][1]
                for g in conflicts), "Given names or surnames coincide")
    require(all(len(g) == 2 for g in both), "Review larger groups")
    selected = {r for g in namesakes + conflicts for r in g}
    require(len(selected) == sum(map(len, namesakes + conflicts)),
            "Comparison groups intersect")

    later = [standard(r, fold) for r in revision]
    later_counts = Counter(later)
    digits = {r[3] for r in later}
    # A transfer between the given and family name columns must not obscure a match.
    joined = {r[0] + r[1] for r in later}
    old_rows = Counter(r[3] for r in first)

    def result(selected):
        rows = [r for g in selected for r in g]
        return dict(groups=len(selected), rows=len(rows),
                    matching_all_fields=sum((Counter(rows) & later_counts).values()),
                    groups_with_one_matching_row=sum(
                        sum((Counter(g) & later_counts).values()) == 1 for g in selected),
                    distinct_full_names=len({r[0] + r[1] for r in rows}),
                    full_names_found=len({r[0] + r[1] for r in rows} & joined),
                    endings_found=len({r[3] for r in rows} & digits))

    dropped = {r[3] for g in conflicts for r in g}
    missing = set(old_rows) - digits
    missing_names = {r[0] + r[1] for r in first if r[3] in missing}
    return dict(original_rows=len(first), complete_rows=len(complete),
                spelling=spelling(original, fold, dropped),
                same_name_different_endings=result(namesakes),
                different_names_same_ending=result(conflicts),
                same_name_same_ending=result(both),
                extra_incomplete_rows_on_conflicting_endings=sum(old_rows[d]-2 for d in dropped),
                names_absent_on_disappearing_endings=len(missing_names - joined))


def spelling(original, fold, conflicts=()):
    # Select by the literal characters in any of the three name fields, including
    # rows with incomplete fields. Look for an ending outside that set.
    selected = []
    other = defaultdict(set)
    in_conflicts = 0
    for given, surname, father, ending in original:
        full = fold(given + surname)
        if set("یک") & set(given + surname + father):
            selected.append((full, ending))
            if ending in conflicts and all(map(fold, (given, surname, father))):
                in_conflicts += 1
        else:
            other[ending].add(full)
    return dict(
        rows_with_persian_yeh_or_kaf=len(selected),
        complete_rows_in_conflicting_pairs=in_conflicts,
        same_ending_elsewhere=sum(s in other for _, s in selected),
        same_full_name=sum(n in other[s] for n, s in selected),
        shorter_form=sum(n not in other[s] and any(x.startswith(n) for x in other[s])
                         for n, s in selected),
    )


def verify(first, revised):
    original = read(first, FIRST_SHA)
    revision = read(revised, {SECOND_SHA})
    counts = compare(original, revision, name)
    require(counts == compare(original, revision, normalize), "Spelling rules change the result")
    require(not id_rules(first), "Unexpected rule in the original ID field")
    rules = id_rules(revised)
    singletons = [s for s in rules if len(s) == 1 and s[0][0] == s[0][1]]
    require(len(rules) == 3 and len(singletons) == 2, "Check the two single-cell rules")
    require(all(2 <= s[0][0] <= len(revision) + 1 for s in singletons),
            "Single-cell rule outside the data rows")
    flagged, number = apply(original, rules)
    before = Counter(r[3] for r in original)
    after = Counter(r[3] for r in revision)
    require(flagged == {s for s in before if before[s] > 1}, "Review repeated values")
    counts["saved_rule"] = dict(
        revision_rows_compared_together=len(revision) - len(singletons),
        revision_rows_flagged=apply(revision, rules)[1],
        original_rows_flagged_if_tested=number,
        original_endings_flagged_if_tested=len(flagged),
        flagged_endings_retained_once=sum(after[s] == 1 for s in flagged),
        flagged_endings_absent=sum(s not in after for s in flagged),
        unflagged_endings_retained_once=sum(after[s] == 1 for s in before.keys() - flagged),
    )
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("revision", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.original, args.revision), indent=2))

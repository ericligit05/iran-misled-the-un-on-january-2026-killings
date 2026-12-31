"""E38. Local, aggregate-only replication from the two workbooks and the Persian PDF."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess
import unicodedata

HASHES = {
    "office.xls": "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78",
    "initial.xls": "141c5b39ae51021ac379c879b1495e2ec0515ab0d620b15f519d923a75ab5bf3",
    "cfa.pdf": "474ba1b1a7a469e3e3fad87fc76ad99118fb48532567f805e31e8291ddcb5dc5",
}
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def norm(value):
    text = unicodedata.normalize("NFKC", value)
    return (
        "".join(c for c in text if unicodedata.category(c) != "Cf")
        .translate(DIGITS)
        .replace("ي", "ی")
        .replace("ك", "ک")
    )


def key(name):
    return "".join(norm(name).split())


def unbracketed(name):
    # Both bracket orders occur in right-to-left PDF extractions.
    short = re.sub(r"\([^()]+\)|\)[^()]+\(", "", name)
    return key(short) or key(name)


def spelling(name):
    return unbracketed(name).translate(str.maketrans("آأئؤ", "اایو"))


def verify(path):
    require(
        sha256(path.read_bytes()).hexdigest() == HASHES[path.name],
        "Unexpected input edition for " + path.name,
    )


def pages(path):
    out = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"], stdout=subprocess.PIPE, check=True
    )
    return out.stdout.decode("utf-8").split("\f")


def workbook(path):
    import xlrd

    initial = path.name == "initial.xls"
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    headers = ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"]
    require(
        sheet.row_values(0) == (headers if initial else ["ردیف"] + headers),
        "Unexpected workbook columns",
    )
    require(sheet.nrows == (2986 if initial else 3039), "Workbook row count changed")
    data = []
    for n in range(1, sheet.nrows):
        values = sheet.row_values(n)
        require(initial or values[0] == n, "Unexpected row ordering")
        given, family, parent, digits = values[-4:]
        require(re.fullmatch(r"\d{10}", digits), "Unexpected suffix format")
        data.append(
            dict(
                row=n + 1,
                name=given + " " + family,
                given=given,
                family=family,
                parent=parent,
                suffix=digits[-6:],
            )
        )
    return data


def children(pdf):
    rows = []
    for page, text in enumerate(pages(pdf)[18:25], 19):
        for line in text.splitlines():
            cells = re.split(r" {2,}", norm(line).strip())
            if len(cells) < 5 or not cells[-1].isdecimal():
                continue
            province, age, name, number = cells[-4:]
            require(
                len(cells) in (5, 6) and int(number) == len(rows) + 1,
                "Child table is not sequential",
            )
            require(
                age in ("کودک", "4.5ماهه") or (age.isdigit() and 0 < int(age) < 18),
                "Unexpected age field",
            )
            rows.append(
                dict(
                    page=page,
                    no=int(number),
                    name=name,
                    age=age,
                    place=province,
                    date=" ".join(cells[:-4]),
                )
            )
    require(len(rows) == 281, "Incomplete child table")
    require(
        len({key(row["name"]) for row in rows}) == len(rows),
        "Repeated name in the child table",
    )
    return rows


def index(rows, transform=key):
    result = defaultdict(list)
    for row in rows:
        k = transform(row["name"])
        require(k, "Empty key")
        result[k].append(row)
    return result


def compare(rows, roster, transform=key):
    office = index(rows, transform)
    right = index(roster, transform)
    require(all(len(v) == 1 for v in right.values()), "Ambiguous child name")
    groups = {"unique": [], "multiple": [], "none": []}
    for k, (child,) in right.items():
        matched = office.get(k, [])
        groups[("none", "unique", "multiple")[min(len(matched), 2)]].append(
            (child, matched)
        )
    return groups


def swap_control(matches, rows):
    """Enumerate ordered pairings excluding zero-change swaps."""
    official = index(rows)
    pairs = [group[0] for _, group in matches]
    altered = collisions = 0
    keys = [(key(a["given"]), key(a["family"])) for a in pairs]
    for given, family in keys:
        for other, swapped in keys:
            alt = given + swapped
            if alt in (given + family, other + swapped):
                continue
            altered += 1
            collisions += len(official.get(alt, [])) == 1
    return {"altered": altered, "unique_hits": collisions}


def totals(first, last, roster):
    left = compare(first, roster)
    right = compare(last, roster)
    index_first, index_last = index(first), index(last)
    previous = {key(c["name"]): v[0] for c, v in left["unique"]}
    retained = [
        (v[0], previous[key(c["name"])])
        for c, v in right["unique"]
        if key(c["name"]) in previous
    ]
    ages = Counter(c["age"] for c, _ in right["unique"])
    return {
        "first": {k: len(v) for k, v in left.items()},
        "revised": {k: len(v) for k, v in right.items()},
        "unique_in_both": len(retained),
        "same_parent_suffix": sum(
            key(a["parent"]) == key(b["parent"]) and a["suffix"] == b["suffix"]
            for a, b in retained
        ),
        "numerical_age": sum(n for age, n in ages.items() if age != "کودک"),
        "category_only": ages["کودک"],
        "age_below_14": sum(
            n
            for age, n in ages.items()
            if age == "4.5ماهه" or (age.isdigit() and int(age) < 14)
        ),
        "age_16_or_17": ages["16"] + ages["17"],
        "preserve_spaces": len(
            compare(last, roster, lambda s: " ".join(norm(s).split()))["unique"]
        ),
        "jan_8_or_9": sum(c["date"] in ("18دی", "19دی") for c, _ in right["unique"]),
        "only_first": sum(key(c["name"]) in index_first for c, _ in right["none"]),
        "only_revised": sum(key(c["name"]) in index_last for c, _ in left["none"]),
        "omit_parentheses": len(compare(last, roster, unbracketed)["unique"]),
        "also_fold_spelling": len(compare(last, roster, spelling)["unique"]),
        "swap": swap_control(right["unique"], last),
    }


def reproduce(directory):
    for filename in HASHES:
        verify(directory / filename)
    return totals(
        workbook(directory / "initial.xls"),
        workbook(directory / "office.xls"),
        children(directory / "cfa.pdf"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    args = parser.parse_args()
    result = reproduce(args.inputs)
    print(json.dumps(result, indent=2, sort_keys=True))

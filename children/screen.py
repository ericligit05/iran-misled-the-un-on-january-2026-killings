"""E38. Check additional collections without printing personal records."""

from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re

from compare import HASHES, children, index, key, require, verify, workbook, spelling
from sources import adult, minor, read

ADDITIONAL = {
    "hrana_fa.pdf": "1a511153f9f3876fe753721901dfd518f2b606ee4471eed1a8f7ad4d8afcb3ad",
    "ifa.pdf": "3ea9bc273057874fa0048ad1bc51ec3cbc7289b7767a9f500dd4ccc5c69f9e03",
    "victims.csv": "2a9b77b9cdcc080a3a405e8246659794a223a6d73e0ae2e39c6d700b49cee32a",
    "bbc.html": "593ddee874354aeaa87c505262226de96a51e7b7654f59b8e1c0fe8b7a39ce32",
    "roshangari.html": "d4719a64e5dcb06f517107027882a6d2770e55430eb02fe0eba5880834e6e9a4",
    "javidnaman.html": "b52272358173733abd597301bc29ecd75d7322ba8c8d39a2200f49d2db518d96",
}


def verify_all(folder):
    for name in HASHES:
        verify(folder / name)
    for name, checksum in ADDITIONAL.items():
        require(
            sha256((folder / name).read_bytes()).hexdigest() == checksum,
            "Unexpected comparison input " + name,
        )


def event_day(text):
    """Return only unambiguous days in these two months of 1404."""
    numbers = re.findall(r"\d+", text)
    if len(numbers) != 1 or "نامشخص" in text:
        return ""
    day = int(numbers[0])
    if day < 1 or day > 30:
        return ""
    if "بهمن" in text:
        base = date(2026, 1, 21)
    elif "دی" in text:
        base = date(2025, 12, 22)
    else:
        return ""
    return (base + timedelta(days=day - 1)).isoformat()


def near(a, b):
    """One insertion, deletion or substitution, ignoring no letters."""
    if len(b) < len(a):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    if len(b) == len(a):
        return sum(u != v for u, v in zip(a, b)) <= 1
    for i, c in enumerate(a):
        if b[i] != c:
            return a[i:] == b[i + 1 :]
    return True


def loose(name):
    # For challenge only. Some PDFs reorder lam and alef.
    return spelling(name).replace("ة", "ه").replace("لا", "ال")


def caution(a, b):
    if a == b:
        return "fold"
    length = min(len(a), len(b))
    if length >= 8 and a[:3] == b[:3] and near(a, b):
        return "edit"
    if length >= 7 and (a.startswith(b) or b.startswith(a)):
        return "prefix"
    return ""


def evaluate(child, matches, first, revised):
    hra = [r for r in matches if r["src"] == "HRA-C" and r["status"] == "تایید شد"]
    day = event_day(child["date"])
    same_area = (
        len(hra) == 1
        and child["place"] not in ("؟", "")
        and hra[0]["place"] == child["place"]
    )
    same_day = len(hra) == 1 and bool(day) and event_day(hra[0]["date"]) == day
    other = {
        r["src"]
        for r in matches
        if minor(r["age"]) and r["src"] in ("T", "IV", "BBC", "INT")
    }
    conflicts = [r for r in matches if adult(r["age"])]
    holds = []
    if conflicts:
        holds.append("adult age")
    if len(first) != 1 or len(revised) != 1:
        holds.append("edition ambiguity")
    elif (
        key(first[0]["parent"]) != key(revised[0]["parent"])
        or first[0]["suffix"] != revised[0]["suffix"]
        or not first[0]["parent"]
    ):
        holds.append("inconsistent parent or suffix")
    if not (same_area and same_day):
        holds.append("no matching HRANA province and day")
    if not child["age"].isdigit():
        holds.append("no age in years")
    if any(
        r["src"] == "HRA-G" and r["place"] not in ("", "نامشخص", child["place"])
        for r in matches
    ):
        holds.append("other province in HRANA general table")
    if any(r["src"] == "IV" and r["date"] and r["date"] != day for r in matches):
        holds.append("other date in IV")
    sept = [
        r
        for r in matches
        if r["src"] == "IHR-S1"
        and all(r[f] == child[f] for f in ("place", "date", "age"))
    ]
    if len(sept) != 1:
        holds.append("no exact September Annex 1 counterpart")
    if any(r["src"] == "IHR-S2" for r in matches):
        holds.append("IHR incomplete or single-source annex")
    numbers = [
        r["age"]
        for r in matches
        if r["src"] in ("IV", "T", "BBC", "INT") and r["age"].isdigit()
    ]
    return dict(
        numbers=bool(numbers) and set(numbers) == {child["age"]},
        hra=bool(hra),
        area=same_area,
        day=same_day,
        both=same_area and same_day,
        adult=bool(conflicts),
        second=bool(hra or other),
        strict=not holds,
        holds=" | ".join(holds),
    )


def screen(first, last, roster, rows):
    left, right, linked = index(first), index(last), index(rows)
    index_roster = index(roster)
    require(len(index_roster) == len(roster), "Repeated child name")
    selected = {}
    for child in roster:
        k = key(child["name"])
        if len(right.get(k, [])) == 1:
            selected[k] = evaluate(child, linked.get(k, []), left.get(k, []), right[k])
    competitors = [(key(r["name"]), loose(r["name"])) for r in rows if adult(r["age"])]
    competitors += [(key(r["name"]), loose(r["name"])) for r in last]
    for k, info in selected.items():
        rival = False
        if info["strict"]:
            a = loose(k)
            rival = any(
                other != k and caution(a, folded) for other, folded in competitors
            )
        info["variant_hold"] = rival
        info["priority"] = info["strict"] and not rival
    return selected


def aggregate(selected):
    results = list(selected.values())
    counts = {
        name: sum(row[name] for row in results)
        for name in (
            "hra",
            "area",
            "day",
            "both",
            "adult",
            "second",
            "strict",
            "priority",
        )
    }
    counts.update(
        n=len(results),
        priority_numeric=sum(x["priority"] and x["numbers"] for x in results),
        conflict_free=sum(not x["adult"] for x in results),
        both_without_adult=sum(x["both"] and not x["adult"] for x in results),
        hra_without_adult=sum(x["hra"] and not x["adult"] for x in results),
        second_without_adult=sum(x["second"] and not x["adult"] for x in results),
    )
    return counts


def revision(first, last, roster, rows):
    left, right, ages = index(first), index(last), index(rows)
    removed = {
        key(r["name"])
        for r in roster
        if key(r["name"]) in left and key(r["name"]) not in right
    }
    endings = {r["suffix"] for k in removed for r in left[k]}
    affected = [r for r in first if r["suffix"] in endings]
    return dict(
        lost_names=len(removed),
        lost_rows=sum(len(left[k]) for k in removed),
        lost_also_hrana=sum(
            any(
                r["src"] == "HRA-C" and r["status"] == "تایید شد"
                for r in ages.get(k, [])
            )
            for k in removed
        ),
        affected_endings=len(endings),
        affected_rows=len(affected),
        surviving_endings=len(endings & {r["suffix"] for r in last}),
        affected_names_retained=sum(key(r["name"]) in right for r in affected),
    )


def full_results(first, last, roster, rows):
    result = aggregate(screen(first, last, roster, rows))
    result["revision"] = revision(first, last, roster, rows)
    return result


def reproduce(folder):
    verify_all(folder)
    return full_results(
        workbook(folder / "initial.xls"),
        workbook(folder / "office.xls"),
        children(folder / "cfa.pdf"),
        read(folder),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    print(json.dumps(reproduce(parser.parse_args().inputs), indent=2, sort_keys=True))

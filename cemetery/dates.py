"""Compare recorded dates with the two presidential lists. Outputs counts only."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from unicodedata import normalize

DIGESTS = {
    "first": "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e",
    "revision": "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78",
    "city": "3f2c9ad4d2c8c4a612f71c204dac728d2e0526fe05f6c4024eaac3a8f8aa3445",
    "repeat": "db116445c0933fda8a0ac0a5bde7d74115e23787bcf09d7109f51223aa950add",
}


def require(test, message):
    if not test:
        raise ValueError(message)


def key(fields):
    def clean(value):
        value = normalize("NFC", value or "").translate(str.maketrans("يىك", "ییک"))
        return re.sub(r"[\s\u200b-\u200f\u202a-\u202e\ufeff\u0640\u064b-\u0652]", "", value)
    return tuple(map(clean, fields))


def inputs(args):
    import xlrd

    for name in ("first", "revision", "repeat"):
        raw = getattr(args, name).read_bytes()
        require(sha256(raw).hexdigest() == DIGESTS[name], "Unexpected input " + name)
    books = []
    for file, count in [(args.first, 2985), (args.revision, 3038)]:
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        require(sheet.nrows == count + 1, "Different national list")
        require(sheet.row_values(0)[-4:] == ["نام", "نام خانوادگی", "نام پدر",
                                             "شش رقم آخر کد ملی"], "Check columns")
        books.append([sheet.row_values(i)[-4:] for i in range(1, sheet.nrows)])
    digest = sha256()
    rows = []
    for file in sorted(args.city.glob("p[0-9][0-9][0-9][0-9].json")):
        data = file.read_bytes()
        digest.update(data)
        rows.extend(json.loads(data)["List"])
    require(digest.hexdigest() == DIGESTS["city"], "Unexpected pages or order")
    require(len(rows) == len({r["Id"] for r in rows}) == 32200, "Check records")
    verified = set()
    for capture in json.loads(args.repeat.read_bytes()):
        offset = capture["first_index"]
        block = rows[offset:offset + 200]
        encoded = json.dumps(block, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        require(capture["http"] == 200 and capture["tls_verify_result"] == 0
                and capture["equal"] == len(block) == 200
                and sha256(encoded.encode()).hexdigest() == capture["list_sha256"],
                "Different municipal records on repeat check")
        verified.update(r["Id"] for r in block)
    return rows, books, verified


def compare(city, books, verified):
    columns = ("Name", "LastName", "Father")
    local = [key(r.get(s) for s in columns) for r in city]
    national = [[key(row[:3]) for row in book] for book in books]
    counts = [Counter(table) for table in [local, *national]]
    pairs = [Counter(k[:2] for k in table) for table in [local, *national]]
    endings = [{k: row[-1] for k, row in zip(keys, book)} for keys, book in zip(national, books)]
    matches, unique_names, later = Counter(), Counter(), {}
    by_day = {i: [] for i in range(8, 14)}
    for row, k in zip(city, local):
        date = row.get("DeathDate") or ""
        if not ("1404/10/18" <= date <= "1404/11/11"):
            continue
        # 11 Dey through 11 Bahman 1404 correspond to 1–31 January 2026.
        day = int(date[-2:]) + (-10 if date[5:7] == "10" else 20)
        hit = (all(k) and all(c[k] == 1 for c in counts)
               and endings[0][k] == endings[1][k])
        if hit:
            require(row["Id"] in verified, "Unconfirmed matched entry")
            matches[day] += 1
            if all(c[k[:2]] == 1 for c in pairs):
                unique_names[day] += 1
        if day in by_day and row["SYear"] == "04":
            require(row["Id"] in verified, "Unconfirmed date comparison")
            if row.get("GraveNumber"):
                by_day[day].append((int(row["SNumber"]), hit))
    for d in (8, 9, 10):
        numbers = sorted(n for n, _ in by_day[d + 3])
        earlier = [n for n, hit in by_day[d] if hit]
        require(len(numbers) >= 10, "Too few comparison entries")
        later[d] = (sum(n > numbers[9] for n in earlier), len(earlier), len(numbers))
    return matches, unique_names, later


def main():
    parser = ArgumentParser(description=__doc__)
    for name in ("city", "first", "revision", "repeat"):
        parser.add_argument(name, type=Path)
    matches, unique, numbered = compare(*inputs(parser.parse_args()))
    require(matches == {8: 40, 9: 106, 10: 69, 11: 6, 12: 5, 13: 1, 14: 1,
                        15: 1, 17: 2, 20: 2}, "Check dates")
    require(unique[10] == 64 and sum(unique[d] for d in range(11, 32)) == 17,
            "Check namesakes")
    require(numbered == {8: (8, 10, 19), 9: (43, 45, 25), 10: (19, 22, 23)},
            "Check grave number restriction")
    print("January dates and matches across series", dict(sorted(matches.items())))
    print("10 January and later, three name fields", sum(matches[d] for d in range(10, 32)))
    print("Requiring a unique given name and surname", sum(unique[d] for d in range(10, 32)))
    print("With grave numbers only (above threshold, matches, later entries)", numbered)


if __name__ == "__main__":
    main()

"""Offline, aggregate-only checks of the municipal age comparison. See METHOD.md."""

import json
import re
import subprocess
import unicodedata
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = {
    "first": {
        "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e",
        "141c5b39ae51021ac379c879b1495e2ec0515ab0d620b15f519d923a75ab5bf3",
    },
    "revised": {"5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78"},
    "children": {"474ba1b1a7a469e3e3fad87fc76ad99118fb48532567f805e31e8291ddcb5dc5"},
    "repeat": {"db116445c0933fda8a0ac0a5bde7d74115e23787bcf09d7109f51223aa950add"},
}
PAGES = "3f2c9ad4d2c8c4a612f71c204dac728d2e0526fe05f6c4024eaac3a8f8aa3445"
FIELDS = ("Name", "LastName", "Father")
MONTH = ((1404, 10, 11), (1404, 11, 11))  # 1–31 January
FOCUS = ((1404, 10, 18), (1404, 10, 20))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def raw(s):
    return "".join(s.split())


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(
        str.maketrans("يك۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "یک01234567890123456789")
    )
    return "".join(c for c in s if unicodedata.category(c) != "Cf")


def key(s):
    return raw(norm(s))


def date(s):
    # 1404 is not a leap year. A date on 30 Esfand in another year
    # requires a separate calendar check before use.
    if not s or not re.fullmatch("[0-9]{4}/[0-9]{2}/[0-9]{2}", s):
        return None
    y, m, d = map(int, s.split("/"))
    if not 1200 <= y <= 1405 or not 1 <= m <= 12:
        return None
    last = 31 if m <= 6 else 30 if m < 12 else 29
    return (y, m, d) if 1 <= d <= last else None


def years(birth, death):
    if not birth or not death or birth > death:
        return None
    return death[0] - birth[0] - int(death[1:] < birth[1:])


def inside(day, period):
    return bool(day and period[0] <= day <= period[1])


def worksheet(file, first):
    import xlrd

    data = xlrd.open_workbook(str(file)).sheet_by_index(0)
    headers = ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"]
    require(
        data.row_values(0) == (headers if first else ["ردیف"] + headers),
        "Unexpected headings",
    )
    require(data.nrows == (2986 if first else 3039), "Unexpected workbook length")
    output = []
    for i in range(1, data.nrows):
        values = data.row_values(i)
        require(first or values[0] == i, "Nonsequential serial")
        g, s, f, digits = values[-4:]
        require(re.fullmatch("0000[0-9]{6}", digits), "Unexpected number field")
        output.append({"row": i + 1, "fields": (g, s, f), "ending": digits[-6:]})
    return output


def child_list(pdf):
    pages = (
        subprocess.check_output(
            ["pdftotext", "-layout", "-f", "19", "-l", "25", str(pdf), "-"]
        )
        .decode()
        .split("\f")
    )
    roster = {}
    for pg, text in enumerate(pages, 19):
        for line in text.splitlines():
            parts = re.split(" {2,}", norm(line).strip())
            if len(parts) < 5 or not parts[-1].isdecimal():
                continue
            province, age, name, no = parts[-4:]
            require(
                int(no) == len(roster) + 1 and key(name) not in roster,
                "Unexpected child roster sequence",
            )
            roster[key(name)] = {
                "no": int(no),
                "age": age,
                "province": province,
                "page": pg,
                "name": name,
                "published": " ".join(parts[:-4]),
            }
    require(len(roster) == 281, "Child roster extraction failed")
    return roster


def municipal(folder, repeat):
    digest = sha256()
    city = {}
    for p in sorted(folder.glob("p[0-9][0-9][0-9][0-9].json")):
        b = p.read_bytes()
        digest.update(b)
        page = json.loads(b)
        n = page["Search"]["PI"]
        require(
            n == int(p.stem[1:]) and len(page["List"]) == 200, "Unexpected page shape"
        )
        for j, item in enumerate(page["List"]):
            city[200 * n + j] = item
    require(
        digest.hexdigest() == PAGES and len(city) == 32200,
        "Different municipal extract",
    )
    require(
        len({x["Id"] for x in city.values()}) == len(city), "Repeated municipal record"
    )
    seen = {}
    for p in json.loads(repeat.read_bytes()):
        require(
            p["http"] == 200 and p["tls_verify_result"] == 0 and p["equal"] == 200,
            "Read verification failed",
        )
        start = p["first_index"]
        block = [city[start + j] for j in range(200)]
        encoded = json.dumps(
            block, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
        require(sha256(encoded).hexdigest() == p["list_sha256"], "Re-read mismatch")
        for j in range(200):
            seen[start + j] = (p["page"], j + 1)
    return city, seen


def enter(data):
    by_triple = defaultdict(list)
    by_name = Counter()
    for r in data:
        triple = tuple(map(key, r["fields"]))
        by_name["".join(triple[:2])] += 1
        if all(triple):
            by_triple[triple].append(r)
    return by_name, by_triple


def pairs(city, seen, first, revised, roster):
    fn, ft = enter(first)
    rn, rt = enter(revised)
    first_ends = Counter(r["ending"] for r in first)
    new_ends = Counter(r["ending"] for r in revised)
    nc = Counter(key(v.get("Name", "") + v.get("LastName", "")) for v in city.values())
    for i, x in city.items():
        fields = tuple(x.get(k, "") for k in FIELDS)
        k = tuple(map(key, fields))
        n = k[0] + k[1]
        b, d = date(x.get("BirthDate")), date(x.get("DeathDate"))
        if not inside(d, MONTH):
            continue
        unique = all(k) and nc[n] == 1 and rn[n] == 1 and len(rt.get(k, ())) == 1
        r = rt[k][0] if unique else None
        original = ft[k][0] if fn[n] == 1 and len(ft.get(k, ())) == 1 else None
        verified = i in seen
        new = bool(r and not first_ends[r["ending"]])
        both = bool(r and original and original["ending"] == r["ending"])
        yield {
            "index": i,
            "fields": fields,
            "name": n,
            "first": original,
            "revised": r,
            "raw_equal": bool(r and fields == r["fields"]),
            "spacing": bool(
                r and tuple(map(raw, fields)) == tuple(map(raw, r["fields"]))
            ),
            "age": years(b, d),
            "first_name_hits": fn[n],
            "revised_name_hits": rn[n],
            "city_name_hits": nc[n],
            "first_end_count": first_ends[r["ending"]] if r else None,
            "revised_end_count": new_ends[r["ending"]] if r else None,
            "birth": b,
            "death": d,
            "main": inside(d, FOCUS),
            "seen": verified,
            "child": roster.get(n),
            "both": both,
            "new": new,
        }


def metrics(city, seen, first, revised, roster):
    rows = list(pairs(city, seen, first, revised, roster))
    focus = [x for x in rows if x["main"]]
    minors = [x for x in focus if x["age"] is not None and x["age"] < 18]
    joined = [x for x in rows if x["revised"]]
    young = [x for x in joined if x["age"] is not None and x["age"] < 18]
    adds = [x for x in joined if x["new"]]
    require(
        all(
            x["spacing"] and x["seen"] and x["revised_end_count"] == 1
            for x in young + adds
        ),
        "Weak or unconfirmed linkage",
    )
    require(
        all(x["first_name_hits"] == 0 for x in adds),
        "New number attached to an old name",
    )
    require(
        all(x["new"] or (x["both"] and x["first_end_count"] == 1) for x in young),
        "Unsettled first edition",
    )
    require(all(x["seen"] for x in rows if x["main"]), "Missing reread coverage")
    rn, _ = enter(revised)
    old = {v["ending"] for v in first}
    last4 = Counter(x["ending"][-4:] for x in revised)
    named = [
        x
        for x in revised
        if key("".join(x["fields"][:2])) in roster
        and rn[key("".join(x["fields"][:2]))] == 1
    ]
    conflicts = [
        x for x in joined if x["child"] and x["age"] is not None and x["age"] >= 18
    ]
    return {
        "municipal_extract": len(city),
        "reread_rows": len(seen),
        "january_rows": len(rows),
        "focus_rows": len(focus),
        "focus_age_unknown": sum(x["age"] is None for x in focus),
        "focus_adults": sum(x["age"] is not None and x["age"] >= 18 for x in focus),
        "focus_U18_before_matching": len(minors),
        "focus_U18_neither_file": sum(not x["first"] and not x["revised"] for x in minors),
        "focus_U18_added_unique_four": sum(
            x["new"] and last4[x["revised"]["ending"][-4:]] == 1 for x in minors
        ),
        "january_unique_triples_with_unique_names": len(joined),
        "january_U18": len(young),
        "january_U18_same_in_both": sum(x["both"] for x in young),
        "january_U18_literal": sum(x["raw_equal"] for x in young),
        "january_U18_even_if_birth_month_and_day_unknown": sum(
            x["death"][0] - x["birth"][0] < 18 for x in young
        ),
        "january_U18_roster_name": sum(bool(x["child"]) for x in young),
        "january_U18_roster_name_and_province": sum(
            bool(x["child"] and x["child"]["province"] == "اصفهان") for x in young
        ),
        "january_U18_roster_name_and_same_age": sum(
            bool(x["child"] and x["child"]["age"] == str(x["age"])) for x in young
        ),
        "january_adult_roster_name": len(conflicts),
        "january_adult_roster_name_other_province": sum(
            x["child"]["province"] != "اصفهان" for x in conflicts
        ),
        "focus_U18": sum(x["main"] for x in young),
        "focus_U18_in_both": sum(x["main"] and x["both"] for x in young),
        "new_endings": sum(x["ending"] not in old for x in revised),
        "new_unique_matches": len(adds),
        "new_unique_matches_focus": sum(x["main"] for x in adds),
        "new_unique_matches_U18": sum(x["new"] for x in young),
        "revised_rows": len(revised),
        "distinct_four": len(last4),
        "repeated_four": sum(v > 1 for v in last4.values()),
        "rows_sharing_last_four": sum(v for v in last4.values() if v > 1),
        "roster_unique_names": len(named),
        "roster_unique_sharing_last_four": sum(
            last4[x["ending"][-4:]] > 1 for x in named
        ),
    }


def load(pages, first, revised, children, repeat):
    for role, p in [
        ("first", first),
        ("revised", revised),
        ("children", children),
        ("repeat", repeat),
    ]:
        require(
            sha256(p.read_bytes()).hexdigest() in FILES[role], "Wrong input for " + role
        )
    return (
        *municipal(pages, repeat),
        worksheet(first, True),
        worksheet(revised, False),
        child_list(children),
    )


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for name in ["pages", "first", "revised", "children", "repeat"]:
        ap.add_argument(name, type=Path)
    report = metrics(*load(**vars(ap.parse_args())))
    print(json.dumps(report, indent=2))
    require(
        report == json.loads((ROOT / "aggregate.json").read_text()),
        "Published aggregates differ",
    )

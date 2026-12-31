"""Rebuild the public controls offline, or repeat the restricted comparison.

With named inputs the --out directory contains confidential data. See README.
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def table(path, records):
    require(records, "An output table would be empty")
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


@lru_cache(maxsize=32768)
def normalize(t):
    t = unicodedata.normalize("NFKC", t)
    t = t.translate(str.maketrans("يىكآأإؤةئ", "ییکاااوهی"))
    return "".join(c for c in t if c.isalpha())


def digits(t):
    return "".join(str(unicodedata.digit(c)) for c in t if c.isdigit())


def check_digit(code):
    if len(code) != 10 or len(set(code)) == 1:
        return False
    rem = sum((10 - i) * int(v) for i, v in enumerate(code[:9])) % 11
    return int(code[9]) == (rem if rem < 2 else 11 - rem)


def national(path):
    import xlrd
    book = xlrd.open_workbook(str(path), formatting_info=True)
    require(book.nsheets == 1, "Unexpected worksheet count")
    sheet = book.sheet_by_index(0)
    require(sheet.ncols in (4, 5), "Unexpected worksheet width")
    require(sheet.row_values(0)[-4:] == ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"],
            "Unexpected header")
    data = []
    for i in range(1, sheet.nrows):
        if sheet.ncols == 5:
            require(sheet.cell_value(i, 0) == i, "Unexpected row counter")
        a, b, p, d = sheet.row_values(i)[-4:]
        number = digits(d)
        require(number.startswith("0000") and len(number) == 10, "Unexpected ID mask")
        name = normalize(a + b)
        require(name, "Empty full name")
        data.append(dict(row=i + 1, given=a, surname=b, father=p, name=name, parent=normalize(p),
                         suffix=number[-6:], style=sheet.cell_xf_index(i, sheet.ncols - 1)))
    return data


def max_density(values, width):
    vals = sorted(map(int, set(values)))
    first = 0
    peak = 0
    for i, v in enumerate(vals):
        while v - vals[first] >= width:
            first += 1
        peak = max(peak, i - first + 1)
    return peak


def national_stats(old, new):
    a, b = (Counter(row["suffix"] for row in data) for data in (old, new))
    require(max(b.values()) == 1, "Repeat in revision")
    novel = set(b) - set(a)
    values = sorted(map(int, novel))
    require(len(values) > 1, "Too few new endings")
    gaps = Counter(y-x for x, y in zip(values, values[1:]))
    width = values[-1] - values[0] + 1
    retained_styles = {r["style"] for r in new if r["suffix"] in a}
    old_by_id = defaultdict(list)
    for r in old:
        old_by_id[r["suffix"]].append(r)
    revised_names = {r["name"] for r in new}
    transition_counts = Counter((a[k], b[k]) for k in set(a) | set(b))
    last_four = Counter(r["suffix"][-4:] for r in new)
    combined = Counter((r["name"], r["suffix"][-4:]) for r in new)
    pairs = {(r["name"], r["parent"]) for r in old}
    repeat_in_revision = {(r["name"], r["parent"]) for r in new if r["suffix"] in a}
    return dict(
        repeated_four=sum(n > 1 for n in last_four.values()),
        rows_with_repeated_four=sum(n for n in last_four.values() if n > 1),
        most_per_name_four=max(combined.values()),
        pairs_repeated_in_revision=sum((r["name"], r["parent"]) in repeat_in_revision
                                       for r in new if r["suffix"] in novel),
        transitions=[[i, j, count] for (i, j), count in sorted(transition_counts.items())],
        gaps=[[step, count] for step, count in sorted(gaps.items())],
        density=[max_density(s, width) for s in [a, b]],
        new_only_style=sum(r["style"] not in retained_styles for r in new),
        earlier_pair=sum((r["name"], r["parent"]) in pairs for r in new if r["suffix"] in novel),
        lost_distinct_names=len({r["name"] for k in set(a)-set(b) for r in old_by_id[k]} - revised_names),
        lost_key_and_name=sum(r["name"] not in revised_names for k in set(a)-set(b) for r in old_by_id[k]),
        new_endings_contiguous=all((r["suffix"] in novel) == (values[0] <= int(r["suffix"]) <= values[-1])
                                   for r in new) and
                               max(r["row"] for r in new if r["suffix"] in novel) -
                               min(r["row"] for r in new if r["suffix"] in novel) + 1 == len(novel))


def alternatives(name):
    # Remove or substitute a parenthetical alias, and rotate word order.
    variants = {name, re.sub(r"\([^)]*\)", "", name),
                re.sub(r"^.*?\((.*?)\)", r"\1", name)}
    forms = set()
    for v in variants:
        words = [normalize(t) for t in v.split() if normalize(t)]
        for i in range(len(words)):
            forms.add("".join(words[i:] + words[:i]))
        forms.add("".join(reversed(words)))
    return forms - {""}


def compare(local, data, old_keys):
    """Rank against one complete edition. Keep independent name and digit routes."""
    from rapidfuzz.distance.Levenshtein import distance
    from rapidfuzz.fuzz import ratio
    full = normalize(local["full_name"])
    father = normalize(local["father"])
    variants = alternatives(local["full_name"]) - {full}
    width = int(local["digits_used"])
    tail = local["printed"][-width:] if width else ""
    candidates = []
    for r in data:
        x, y, d = r["name"], r["parent"], r["suffix"]
        edits = distance(full, x)
        alt = min((distance(v, x) for v in variants), default=999)
        surname = normalize(r["surname"])
        given = normalize(r["given"])
        parent = "same" if father and father == y else "different" if father and y else "unknown"
        mismatch = sum(a != b for a, b in zip(tail, d[-width:])) if width else None
        # Both directions are searched, but a shorter national name alone never confirms a link.
        prefix = x.startswith(full) and x != full and len(full) >= 8
        reverse = full.startswith(x) and full != x
        similarity = ratio(full, x)
        same_name = not edits
        same_digits = mismatch == 0
        rule, strength = "", 0
        if same_digits and (same_name or (parent == "same" and similarity >= 55)
                            or (parent != "different" and (similarity >= 60 or not alt))):
            rule, strength = "suffix with name support", 50
        if same_name and parent != "different":
            rule = "exact name"
            strength = 70 + 5 * (parent == "same") + 10 * same_digits
        if not strength and parent != "different" and (not alt or prefix or
                (edits <= 2 and similarity >= 90)):
            rule = "variant" if not alt else "shorter local name" if prefix else "small edit"
            strength = 40 + 5 * (parent == "same")
        item = dict(row=r["row"], name_edits=edits, alternate_edits=alt if alt != 999 else "",
                    parent=parent, digit_mismatches=mismatch if width else "", suffix_width=width,
                    last_four=bool(width >= 4 and tail[-4:] == d[-4:]),
                    new_ending=d not in old_keys, longer_national=prefix, shorter_national=reverse,
                    given_at_start=bool(given and full.startswith(given)),
                    surname_at_end=bool(surname and full.endswith(surname)),
                    rule=rule, strength=strength, similarity=round(similarity, 3))
        candidates.append(item)
    ordered = sorted(candidates, key=lambda z: (-z["strength"], z["name_edits"], -z["similarity"],
                                               z["row"]))
    first = ordered[0]
    chosen = first if first["strength"] else None
    ambiguous = bool(chosen and ordered[1]["strength"] == chosen["strength"])
    # Capture plausible rivals and examples from several independent searches even when all are weak.
    routes = defaultdict(set)

    def take(group, key, label, count=2):
        for hit in sorted(group, key=key)[:count]:
            routes[hit["row"]].add(label)

    def by_name(z):
        return z["name_edits"], -z["similarity"], z["row"]

    take(candidates, by_name, "nearest full name", 3)
    take(candidates, lambda z: (-z["similarity"], z["name_edits"]), "closest relative spelling")
    if variants:
        take(candidates, lambda z: (z["alternate_edits"], z["name_edits"]), "alias or word order")
    if father:
        take([z for z in candidates if z["parent"] == "same"], by_name, "same father")
    if width:
        take(candidates, lambda z: (z["digit_mismatches"], *by_name(z)), "nearest digits")
    for z in candidates:
        for flag, label in [(z["strength"], "link rule"), (z["name_edits"] <= 2, "within two edits"),
                            (z["alternate_edits"] == 0, "alternate exact"),
                            (z["digit_mismatches"] == 0, "same suffix"), (z["last_four"], "same last four"),
                            (z["shorter_national"] or z["longer_national"], "prefix")]:
            if flag:
                routes[z["row"]].add(label)
    summary = dict(exact=sum(z["name_edits"] == 0 for z in candidates),
                   suffix_hits=sum(z["digit_mismatches"] == 0 for z in candidates),
                   min_edits=min(z["name_edits"] for z in candidates),
                   min_alternate=min((z["alternate_edits"] for z in candidates if z["alternate_edits"] != ""), default=""),
                   one_digit_name_near=sum(z["digit_mismatches"] == 1 and z["name_edits"] <= 2 for z in candidates),
                   last_four=sum(z["last_four"] for z in candidates),
                   both_near=sum(z["name_edits"] <= 2 and z["last_four"] for z in candidates),
                   ambiguous=ambiguous)
    retained = [dict(z, routes=" | ".join(sorted(routes[z["row"]]))) for z in ordered if z["row"] in routes]
    return chosen, retained, summary


def check_sources(base):
    for record in read(base/"sources.csv"):
        p = base/record["file"]
        require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == record["sha256"],
                "A source does not match sources.csv")
    nd = base/"originals"/"national"
    import base64
    for file, index, stamp in [("first.xls", "presidency", "20260201174102"),
                               ("revised.xls", "government", "20260203192748"),
                               ("revised.xls", "presidency", "20260206120410"),
                               ("revised.pdf", "government", "20260203193123")]:
        digest = base64.b32encode(hashlib.sha1((nd/file).read_bytes()).digest()).decode()
        require(any(stamp in line and digest in line for line in (nd/(index+"-cdx.txt")).read_text().splitlines()),
                "Archive index check failed")


def cross_checks(nd, new):
    import subprocess
    import xlrd
    a, b = [xlrd.open_workbook(str(nd/f)).sheet_by_index(0) for f in ["first.xls", "isna.xls"]]
    require((a.nrows, a.ncols) == (b.nrows, b.ncols) and
            all(a.row_values(i) == b.row_values(i) for i in range(a.nrows)), "Mirror cells differ")
    text = subprocess.run(["pdftotext", "-layout", str(nd/"revised.pdf"), "-"],
                          capture_output=True, check=True).stdout.decode("utf8")
    require([digits(d) for d in re.findall(r"\d{10}", text)] ==
            ["0000"+r["suffix"] for r in new], "PDF sequence differs")



def literal_words(s):
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Cf").split())


def minimal_name(s):
    s = s.replace("ي", "ی").replace("ك", "ک")
    return "".join(c for c in s if not c.isspace() and unicodedata.category(c) != "Cf")


def blind_trials(local, revision, old):
    # Suffixes play no role in selecting the national row.
    trials = {"literal_words": (literal_words, True), "minimal": (minimal_name, True),
              "normalized": (normalize, True), "ignore_father": (normalize, False)}
    out, log = {}, []
    for label, (transform, use_father) in trials.items():
        totals = Counter()
        names = defaultdict(list)
        for r in revision:
            names[transform(r["given"] + " " + r["surname"])].append(r)
        for loc in local:
            width = int(loc["digits_used"])
            if not width:
                continue
            matches = names[transform(loc["full_name"])]
            if use_father and loc["father"]:
                matches = [r for r in matches if transform(r["father"]) == transform(loc["father"])]
            if len(matches) != 1:
                continue
            r = matches[0]
            group = "retained" if r["suffix"] in old else "new"
            mismatches = sum(a != b for a,b in zip(loc["printed"][-width:], r["suffix"][-width:]))
            totals[group, mismatches] += 1
            log.append(dict(test=label, key=loc["key"], revised_row=r["row"], group=group,
                            father_supplied=bool(loc["father"]), compared=width, differing=mismatches))
        out[label] = [[*k,v] for k,v in sorted(totals.items())]
    return out, log


def four_digit_trials(local, revision, selected):
    records = {r["key"]: r for r in local}
    four = {r["suffix"][-4:] for r in revision}
    trials = defaultdict(Counter)
    minimal = [row for row in selected if row["test"] == "minimal"]
    same_sources = {records[row["key"]]["source"] for row in minimal if row["group"] == "new"}
    for row in selected:
        loc = records[row["key"]]
        national_row = revision[row["revised_row"] - 2]
        tail = loc["printed"][-4:]
        row["four_agree"] = tail == national_row["suffix"][-4:]
        row["four_anywhere"] = tail in four
        subgroups = [row["test"]]
        if row["test"] == "minimal":
            if loc["source"] in same_sources:
                subgroups.append("same_sources")
            if loc["county"] == "Rasht":
                subgroups.append("rasht")
            if int(loc["digits_used"]) == 6 and check_digit(loc["printed"]):
                subgroups.append("full_valid")
        for sub in subgroups:
            hits = trials[sub, row["group"]]
            hits["pairs"] += 1
            hits["full_width"] += row["differing"] == 0
            hits["four_agree"] += row["four_agree"]
            hits["four_anywhere"] += row["four_anywhere"]
    require(len({r["revised_row"] for r in minimal}) == len(minimal), "Reused name-only row")
    return [[sub, group, hits["pairs"], hits["full_width"], hits["four_agree"], hits["four_anywhere"]]
            for (sub, group),hits in sorted(trials.items())]


def audit(base, out):
    check_sources(base)
    nd = base/"originals"/"national"
    a, b = national(nd/"first.xls"), national(nd/"revised.xls")
    cross_checks(nd, b)
    old = {r["suffix"] for r in a}
    new = {r["suffix"] for r in b}
    local = read(base/"local_rows.csv")
    notes = {r["key"]: r for r in read(base/"review.csv")}
    require(len(set(r["key"] for r in local)) == len(local), "Duplicate local key")
    require(set(notes) <= {r["key"] for r in local}, "Unknown override")
    cases, candidates, groups = [], [], []
    counties, screen, agreement, screens = {}, Counter(), Counter(), Counter()
    rows_per_key = Counter(r["suffix"] for r in a)
    gone = sorted(old - new)
    for r in a:
        if r["suffix"] in gone:
            groups.append(dict(group=gone.index(r["suffix"])+1, original_row=r["row"],
                               size=rows_per_key[r["suffix"]], given=r["given"], surname=r["surname"],
                               father=r["father"], suffix=r["suffix"],
                               revised_exact_names=sum(t["name"] == r["name"] for t in b)))
    for loc in local:
        key = loc["key"]
        require((base/loc["source"]).is_file(), "Unknown local source")
        width, raw = int(loc["digits_used"]), loc["printed"]
        require(raw == digits(raw) and 0 <= width <= min(6, len(raw)), "Invalid local transcription")
        tail = raw[-width:] if width else ""
        real_full = len(raw) == 10 and width == 6 and loc["county"] != "Shaft"
        valid = check_digit(raw)
        entry = {k: v for k, v in loc.items() if k != "printed"}
        entry.update(local_ending=tail, printed_length=len(raw), full_field=real_full,
                     checksum_pass=valid if real_full else "", raw_checksum_screen=valid)
        note = notes.get(key, {})
        entry["review_note"] = note.get("rationale", "")
        picks, stats = [], []
        for edition, data in [("original", a), ("revised", b)]:
            chosen, shortlist, overview = compare(loc, data, old)
            if note.get("decision") == "link":
                target = int(note[edition+"_row"])
                chosen = next(z.copy() for z in shortlist if z["row"] == target)
                chosen["rule"] = "reviewed link"
            if note.get("decision") in {"open", "set aside"}:
                chosen = None
            if overview["ambiguous"]:
                require(note.get("decision") in {"open", "set aside", "link"}, "Unresolved tie")
            for z in shortlist:
                nr = data[z["row"]-2]
                disposition = "selected" if chosen and z["row"] == chosen["row"] else "alternative"
                candidates.append(dict(key=key, edition=edition, disposition=disposition, **z,
                                       given=nr["given"], surname=nr["surname"], father=nr["father"],
                                       suffix=nr["suffix"]))
            picks.append(chosen)
            stats.append(overview)
            fields = {"row": "", "given": "", "surname": "", "father": "", "suffix": "",
                      "rule": "", "name_edits": "", "digit_mismatches": ""}
            if chosen:
                nr = data[chosen["row"]-2]
                for field in fields:
                    fields[field] = nr[field] if field in nr else chosen[field]
            entry.update({edition+"_"+k: v for k, v in {**fields, **overview}.items()})
        left, right = picks
        status = "both" if left and right else "first_only" if left else "revised_only" if right else "unmatched"
        if note.get("decision") == "open":
            status = "open"
        if note.get("decision") == "set aside":
            status = "overlap"
        entry["outcome"] = status
        if status == "first_only":
            require(entry["original_suffix"] in gone, "First-only case has a surviving ending")
        if status == "revised_only":
            require(right["new_ending"], "Revised-only case has an earlier ending")
        if real_full and not valid:
            screens["failed_full_checks"] += 1
        if valid:
            screen["checksum_pass"] += 1
            if not real_full:
                screen["masked_pass"] += 1
            if raw[-6:] not in old | new:
                screen["no_six"] += 1
                if not any(z["exact"] for z in stats):
                    screen["neither"] += 1
                    if not real_full:
                        tier = "masked"
                    elif status == "revised_only":
                        tier = "prefix" if right["longer_national"] else "small_edit"
                    else:
                        require(status == "unmatched", "Review checksum exclusions")
                        tier = "full_unmatched"
                    screen[tier] += 1
                    entry["screen_decision"] = tier
        entry.setdefault("screen_decision", "")
        if status != "overlap" and right and width:
            tier = "retained"
            if right["new_ending"]:
                tier = {"exact name": "exact", "small edit": "edited",
                        "shorter local name": "short"}[right["rule"]]
            agreement[(tier, right["digit_mismatches"], right["parent"] == "same",
                       valid and real_full)] += 1
        county = counties.setdefault(loc["county"], Counter())
        county[status] += 1
        if status == "unmatched":
            require(not any(s["exact"] or s["suffix_hits"] for s in stats), "Recheck unlinked records")
            category = "full" if valid and real_full else "short" if len(raw) in (7, 9) and width == 6 else "partial"
            county[category] += 1
            entry["unmatched_type"] = category
            min_edits = min(s["min_edits"] for s in stats)
            min_alt = min((s["min_alternate"] for s in stats if s["min_alternate"] != ""), default=999)
            widths = [k for k in [4, 5, 6] if k <= width and any(z.endswith(tail[-k:]) for z in old | new)]
            entry["longest_tail_hit"] = max(widths, default=0)
            # Exhaustive cross-check independent of shortlist selection.
            from rapidfuzz.distance.Levenshtein import distance
            near = any(distance(normalize(loc["full_name"]), r["name"]) <= 3 and
                               sum(i != j for i, j in zip(tail[-4:], r["suffix"][-4:])) <= 1 for r in a+b)
            screens[(category, min(min_edits, 4), min(min_alt, 4), entry["longest_tail_hit"], near)] += 1
        entry.setdefault("unmatched_type", "")
        entry.setdefault("longest_tail_hit", "")
        cases.append(entry)
    for label in ["original_row", "revised_row"]:
        selected = [r[label] for r in cases if r[label]]
        require(len(set(selected)) == len(selected), "National row reused")
    require(not out.exists() or not any(out.iterdir()), "Use an empty restricted output folder")
    out.mkdir(parents=True, exist_ok=True, mode=0o700)
    blind, sample = blind_trials(local, b, old)
    four_digit = four_digit_trials(local, b, sample)
    table(out/"blind.csv", sample)
    table(out/"cases.csv", cases)
    table(out/"candidates.csv", candidates)
    table(out/"removed_groups.csv", groups)
    controls = dict(national=national_stats(a, b), screen=dict(screen), blind=blind, four_digit=four_digit,
                    counties={k: dict(v) for k, v in counties.items()},
                    agreement=[[*k, v] for k, v in sorted(agreement.items())],
                    sensitivity=[[*k, v] for k, v in sorted((k,v) for k,v in screens.items() if isinstance(k,tuple))],
                    failed_full_checks=screens["failed_full_checks"])
    (out/"controls.json").write_text(json.dumps(controls, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    return controls


CONTROL_SHA = "3cc8111ba0123321954a379d76acca1e2040e0576f5de2e36ad85cb8a1d86bc2"
FIRST_SHA = {"093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e",
             "141c5b39ae51021ac379c879b1495e2ec0515ab0d620b15f519d923a75ab5bf3"}
SECOND_SHA = "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78"


def summarize(d):
    n = d["national"]
    flow = n["transitions"]
    old_rows, new_rows = [sum(z[i]*z[2] for z in flow) for i in (0, 1)]
    distinct = [sum(z[2] for z in flow if z[i]) for i in (0, 1)]
    new = sum(m for i, j, m in flow if i == 0)
    old = sum(m for i, j, m in flow if j == 0)
    retired = sum(i*m for i, j, m in flow if j == 0)
    require(all(j <= 1 and (i != 1 or j == 1) for i, j, m in flow), "Unexpected transition")
    require(distinct[0] - old + new == distinct[1], "Ending counts do not reconcile")
    steps = sum(m for g,m in n["gaps"])
    width = 1 + sum(g*m for g,m in n["gaps"])
    require(steps == new - 1 and n["density"][1] == new and n["new_endings_contiguous"],
            "The new-ending comparison failed")
    require(n["lost_key_and_name"] == retired and n["lost_distinct_names"] <= retired, "Recheck name losses")
    print(f"Distinct normalized full names on removed endings with no exact revised hit {n['lost_distinct_names']}.")
    print(f"Workbook data rows {old_rows} and {new_rows}. Distinct endings {distinct[0]} and {distinct[1]}.")
    print(f"Disappearing endings {old} covering {retired} rows. New endings {new}.")
    print(f"Maximum distinct endings in a span of {width} integers {n['density']}. "
          f"Unit steps {dict(n['gaps'])[1]} of {steps}.")
    totals = Counter()
    for county, row in d["counties"].items():
        totals.update(row)
        require(sum(row.get(k, 0) for k in ["short", "partial", "full"]) == row.get("unmatched", 0),
                "County breakdown differs")
    size = sum(totals[k] for k in ["both", "first_only", "revised_only", "open", "unmatched"])
    print(f"Local lines {size + totals['overlap']}. After overlaps {size}. "
          f"Both {totals['both']}, first only {totals['first_only']}, revised only {totals['revised_only']}, "
          f"open {totals['open']}, unmatched {totals['unmatched']}.")
    screen = d["screen"]
    complete = screen["neither"] - screen["masked"] - screen["small_edit"] - screen["prefix"]
    require(complete == screen["full_unmatched"] == totals["full"], "Checksum screen differs")
    print(f"Raw checksum and double absence {screen['neither']}. After masked and variant exclusions {complete}.")
    for kind in ["full", "partial", "short"]:
        require(sum(row[-1] for row in d["sensitivity"] if row[0] == kind) == totals[kind],
                "Alternative-candidate counts differ")
    strong = sum(m for kind, dist, alt, hit, near, m in d["sensitivity"]
                 if kind == "full" and min(dist, alt) > 2)
    print(f"Full records remaining after excluding every name within two edits {strong}.")
    require(not any(row[-2] for row in d["sensitivity"]), "Close combined alternative found")
    for label, trial in d["blind"].items():
        pairs = []
        for name in ["new", "retained"]:
            count = sum(m for key, diff, m in trial if key == name)
            agree = sum(m for key, diff, m in trial if key == name and not diff)
            pairs.append((agree, count))
        print(f"{label} digit agreements, new {pairs[0][0]}/{pairs[0][1]}, retained {pairs[1][0]}/{pairs[1][1]}.")
        require(all(diff >= 5 for group, diff, m in trial if group == "new"), "Check new value mismatches")
    for trial, group, pairs, same, four, anywhere in d["four_digit"]:
        require(same <= four <= anywhere <= pairs, "Inconsistent four-digit controls")
        if trial in ("minimal", "same_sources", "full_valid", "rasht"):
            print(f"{trial} {group}, last four agree {four}/{pairs}, present anywhere {anywhere}/{pairs}.")
    print(f"Rows with repeating four-digit endings {n['rows_with_repeated_four']}, "
          f"repeated values {n['repeated_four']}, maximum per name and ending {n['most_per_name_four']}.")
    linked = sum(row[-1] for row in d["agreement"] if row[0] != "retained")
    require(linked == totals["revised_only"], "Expanded comparison differs")
    require(all(diff >= 5 for kind,diff,fa,full,m in d["agreement"] if kind != "retained"),
            "Check expanded revision-only group")
    print(f"Expanded revision-only comparison {linked} conflicts.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--controls", type=Path, default=Path(__file__).with_name("controls.json"))
    g = p.add_mutually_exclusive_group()
    g.add_argument("--workbooks", type=Path, nargs=2, metavar=("FIRST", "REVISED"))
    g.add_argument("--restricted", type=Path, metavar="SOURCE_FOLDER")
    p.add_argument("--out", type=Path, help="Empty confidential destination for case files")
    args = p.parse_args()
    require(bool(args.restricted) == bool(args.out), "Use --restricted and --out together")
    require(hashlib.sha256(args.controls.read_bytes()).hexdigest() == CONTROL_SHA,
            "Control file differs from the audited edition")
    expected = json.loads(args.controls.read_text(encoding="utf-8"))
    if args.workbooks:
        a, b = args.workbooks
        require(hashlib.sha256(a.read_bytes()).hexdigest() in FIRST_SHA and
                hashlib.sha256(b.read_bytes()).hexdigest() == SECOND_SHA, "Different workbook edition")
        actual = national_stats(national(a), national(b))
        require(actual == expected["national"], "Workbook aggregates differ")
        print("Recomputed national figures from both workbooks. Local figures use published controls.")
    elif args.restricted:
        import os
        os.umask(0o077)
        require(audit(args.restricted, args.out) == expected, "Case reconstruction differs")
        print("Rebuilt all controls. The output contains identifying data. Keep it restricted.")
    else:
        print("Aggregate cross-check only. No names or spreadsheets were read.")
    summarize(expected)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, ImportError, KeyError, StopIteration) as exc:
        sys.exit("Check failed. " + str(exc))

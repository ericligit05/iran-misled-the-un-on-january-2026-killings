"""Offline comparison. Inputs and --private-out files contain personal information."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata as ud

from bs4 import BeautifulSoup
from rapidfuzz.distance import Levenshtein
import xlrd


def require(test, label):
    if not test:
        raise ValueError(label)


def key(s):
    s = ud.normalize("NFKC", s).translate(str.maketrans("يىكآأإؤةئ", "ییکاااوهی"))
    return "".join(x for x in s if x.isalpha())


def digits(s):
    return "".join(str(ud.digit(x)) for x in s if x.isdigit())


def national(path):
    b = xlrd.open_workbook(str(path))
    sheet = b.sheet_by_index(0)
    require(b.nsheets == 1 and sheet.ncols in (4, 5), "Unexpected workbook")
    require(sheet.row_values(0)[-4:] == ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"], "Check header")
    rows = []
    for i in range(1, sheet.nrows):
        given, surname, parent, masked = sheet.row_values(i)[-4:]
        s = digits(masked)
        require(len(s) == 10 and s.startswith("0000"), "Nonstandard mask")
        rows.append(dict(row=i+1, given=given, surname=surname, father=parent,
                         name=key(given+surname), suffix=s[-6:]))
    return rows


def source_files(folder):
    with (folder/"sources.csv").open(encoding="utf-8-sig", newline="") as f:
        files = {}
        for r in csv.DictReader(f):
            p = folder/r["file"]
            require(sha256(p.read_bytes()).hexdigest() == r["sha256"], "Source integrity " + r["code"])
            require(r["code"] not in files, "Duplicate code")
            files[r["code"]] = p
    return files


def body(path, selector):
    node = BeautifulSoup(path.read_text(encoding="utf8"), "lxml").select_one(selector)
    require(node is not None, "Missing selector " + path.stem)
    return node


def paragraph(path, selector, index):
    return body(path, selector).select("p")[index].get_text(" ", strip=True)


# Whole groups delimited by Persian quotation marks. Drop opening quotation of
# the publisher in AD. The lead in IS titles just the first entry "martyr".
QUOTES = {"QD": (1, 0, 10), "TC": (1, 0, 5), "IS": (0, 0, 8),
          "KR": (3, 0, 8), "AD": (1, 1, 3)}
# In unquoted prose use reviewed zero-based, half-open token indexes.
# Tokens are split at whitespace. Ranks, conjunctions and locations are outside.
TOKENS = {
    "EA": (1, [(22,24),(24,26),(26,29),(29,31),(31,33),(34,36)]),
    "ID": (0, [(36,38),(38,40),(40,42),(42,44),(44,46),(47,49)]),
    "RA": (7, [(6,8),(8,10),(11,13)]),
    "RB": (0, [(39,41),(42,44)]),
    "QJ": (1, [(12,14),(14,16),(16,18),(18,20),(20,22),(23,25),(29,31),(34,36),(39,41),(45,47)]),
    "KN": (2, [(7,9),(9,11),(12,15),(20,23),(23,26),(27,29),(34,36)]),
    "KF": (0, [(5,7),(11,13),(23,25)]),
    "MA": (9, [(7,9),(9,11),(11,13),(14,16),(20,23),(27,29),(34,36)]),
    "TM": (1, [(17,19),(19,21),(21,24),(24,26),(27,29)]),
    "AJ": (0, [(17,19),(24,26),(30,33)]),
    "FD": (0, [(15,17),(18,20)]),
    "GD": (0, [(15,17),(17,19),(20,22)]),
}


def groups(files):
    out = {}
    for code, (index, start, count) in QUOTES.items():
        t = paragraph(files[code], "article", index)
        q = re.findall("«([^»]+)»", t)[start:]
        require(len(q) == count, "Review segment " + code)
        if code == "IS":
            require(q[0].startswith("شهید "), "Review first title")
            q[0] = q[0].removeprefix("شهید ")
        out[code] = q
    for code, (index, offsets) in TOKENS.items():
        text = paragraph(files[code], ".body" if code == "AJ" else "article", index)
        tokens = text.split()
        out[code] = [" ".join(tokens[i:j]).strip(" ،.؛«»") for i,j in offsets]
    t = paragraph(files["PA"], ".body", 2)
    out["PA"] = [s.strip(" ،.\u200c").removesuffix(" و") for s in t.split("شهید")[1:]]
    require(len(out["PA"]) == 28, "Check police series")
    require([key(x) for x in out["QD"]] ==
            [key(x) for x in re.findall("«([^»]+)»", paragraph(files["QD2"], "article", 1))],
            "Qazvin alternate address")
    return out


def indexing(rows, field):
    result = defaultdict(list)
    for row in rows:
        result[row[field]].append(row)
    return result


def state(x, y):
    if x and y:
        return "both"
    return "first_only" if x else "revision_only" if y else "neither"


def rowrefs(rows):
    return " ".join(str(r["row"]) for r in rows)


def compare(groupset, first, revised):
    A, B = indexing(first, "name"), indexing(revised, "name")
    old_ids = indexing(first, "suffix")
    new_ids = indexing(revised, "suffix")
    block = [r for r in revised if r["suffix"] not in old_ids]
    lost = [r for r in first if r["suffix"] not in new_ids]
    controls = {}
    local, alternatives = [], []
    references = defaultdict(list)
    for code, items in sorted(groupset.items()):
        count = Counter()
        for number, name in enumerate(items, 1):
            s = key(name)
            require(len(s) > 4, "Empty or implausibly short item")
            tag = code + "-" + str(number).zfill(2)
            references[s].append(tag)
            category = state(A[s], B[s])
            count[category] += 1
            if len(A[s]) > 1 or len(B[s]) > 1:
                count["nonunique"] += 1
            f = [r for r in lost if r["name"] == s]
            b = [r for r in block if r["name"] == s]
            all_distances = []
            for version, rows in (("first",first),("revised",revised)):
                dist = [(Levenshtein.distance(s, r["name"]), r) for r in rows]
                best = min(d for d,r in dist)
                all_distances.append(best)
                for d,r in dist:
                    flags = []
                    if not d:
                        flags.append("exact")
                    elif s in r["name"] or r["name"] in s:
                        flags.append("containment")
                    if d == best:
                        flags.append("nearest")
                    if 0 < d <= 2:
                        flags.append("edit1or2")
                    if not flags:
                        continue
                    alternatives.append(dict(item=tag,edition=version,edits=d,reason=" ".join(flags),**r))
            local.append(dict(item=tag,printed=name,key=s,status=category,
                              first=rowrefs(A[s]),revised=rowrefs(B[s]),block=rowrefs(b),lost=rowrefs(f),
                              nearest_first=all_distances[0],nearest_revision=all_distances[1]))
        controls[code] = dict(total=len(items), **{k:count[k] for k in
                                      ("both","first_only","revision_only","neither","nonunique")})
    def audit(rows):
        return [dict(**r,items=" ".join(references[r["name"]])) for r in rows]
    short = [v["key"] for v in local if v["status"]=="neither"]
    def prefixes(rows):
        return sum(any(r["name"].startswith(q) for r in rows) for q in short)
    exact_renderings=sum(v["status"]=="revision_only" and any(
        v["printed"]==" ".join(w for w in (r["given"],r["surname"]) if w)
        for r in B[v["key"]]) for v in local)
    stats = dict(first=len(first), revised=len(revised), new_suffixes=len(block),
                 revision_only_matching_renderings=exact_renderings,
                 unmatched_prefix_first=prefixes(first),unmatched_prefix_revision=prefixes(revised),
                 unmatched_prefix_block=prefixes(block),
                 totals=dict(Counter(v["status"] for v in local)),
                 lost_suffixes=len(set(old_ids)-set(new_ids)), lost_rows=len(lost),
                 local_mentions=len(local), distinct_local_strings=len(references),
                 new_rows_with_string=sum(r["name"] in references for r in block),
                 lost_rows_with_string=sum(r["name"] in references for r in lost), groups=controls)
    return stats, {"mentions":local,"choices":alternatives,"new":audit(block),"lost":audit(lost)}


def save(folder, stem, data):
    folder.mkdir(exist_ok=True, parents=True, mode=0o700)
    with (folder/(stem+".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


def run():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path, help="Protected input directory")
    p.add_argument("--private-out", type=Path, help="Write identifying tables only to protected storage")
    p.add_argument("--check", type=Path, help="Compare aggregate output to supplied JSON")
    args = p.parse_args()
    files = source_files(args.folder)
    first, revised = [national(files[code]) for code in ("first","revised")]
    stats, tables = compare(groups(files), first, revised)
    if args.check:
        require(json.loads(args.check.read_text()) == stats, "Control mismatch")
    if args.private_out:
        for name, data in tables.items():
            save(args.private_out, name, data)
    print(json.dumps(stats, sort_keys=True, indent=2))


if __name__ == "__main__":
    run()

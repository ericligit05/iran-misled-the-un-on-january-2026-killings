"""Check the date, investigation and national-list matches without printing names.

Run with Python 3, xlrd and lxml. Pass the extracted investigative directory.
"""

import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import xlrd
from lxml import html


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def clean(s):
    return "".join(c for c in s if unicodedata.category(c) != "Cf").translate(
        str.maketrans("يك", "یک")
    )


def compact(s):
    return "".join(clean(s).split())


def insist(condition, message):
    if not condition:
        raise ValueError(message)


def one(pattern, text):
    hits = re.findall(pattern, clean(text))
    insist(len(hits) == 1, "Expected exactly one passage for " + pattern[:16])
    return hits[0]


def main(base):
    directory = base / "kuhdasht"
    files = {}
    with (directory / "sources.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            file = directory / row["file"]
            insist(digest(file) == row["sha256"], "Source changed " + row["key"])
            files[row["key"]] = file

    def passage(key, line):
        tree = html.fromstring(files[key].read_text(encoding="utf-8", errors="replace"))
        return " ".join(
            " ".join(clean(e.text_content()).split())
            for e in tree.xpath(
                '//p|//h1|//h2|//h3|//div[contains(@class,"js-message_text")]'
            )
            if e.sourceline == line
        )

    death = passage("kdMZorderPage", 50)
    name = one(r"منجر به شهادت (.+?)، اهل شهرستان کوهدشت", death)
    insist("دهم دیماه ۱۴۰۴" in death, "Death date")
    order = passage("kdMZorderPage", 53)
    for term in ("شعبه ویژه", "بررسیهای میدانی", "جمعآوری مستندات"):
        insist(term in order, "Inquiry")
    insist("پرونده قضایی تشکیل شده" in passage("kdMZprosecutorPage", 53), "Case opened")
    police = passage("kdPoliceText", 798)
    insist(
        "در پی حوادث و اعتراضات اخیر شهر کوهدشت" in police
        and compact(name) in compact(police),
        "Protest context",
    )
    province = json.loads(files["province"].read_text(encoding="utf-8"))
    insist(
        province["c"] == 200 and province["u"].startswith("https://lorestan.isaar.ir/"),
        "Provincial source",
    )
    reports = [" ".join(clean(province["x"]).split()), passage("kdEI", 612)]
    family = []
    for text in reports:
        insist(compact(name + "، فرزند") in compact(text), "Name before patronymic")
        family.append(one(r"فرزند (.+?)، متولد (.+?) و از نیروهای بسیجی", text))
    insist(family[0] == family[1], "Father and birth wording")
    father = family[0][0]
    variant = one(r"در این میان، (.+?)، جوان بسیجی", passage("kdContext", 2276))
    insist(compact(variant) != compact(name), "Alternative name")
    results = []
    for edition, expected in [
        ("first", "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e"),
        ("revised", "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78"),
    ]:
        book = base / "register" / "originals" / "national" / (edition + ".xls")
        insist(digest(book) == expected, "Workbook changed")
        sheet = xlrd.open_workbook(str(book)).sheet_by_index(0)
        hits = []
        for i in range(1, sheet.nrows):
            a, b, c, d = sheet.row_values(i)[-4:]
            key = compact(a + b)
            insist(key != compact(variant), "Other name also occurs")
            if key == compact(name):
                hits.append((i + 1, c, d))
        insist(len(hits) == 1, "Non-unique full name or no match")
        row, c, d = hits[0]
        insist(compact(c) == compact(father), "Father")
        insist(isinstance(d, str) and re.fullmatch("0000[0-9]{6}", d), "ID field")
        results.append(d)
        print(edition, "row", row, "one name match, father agrees, alternate absent")
    insist(len(set(results)) == 1, "Different ID endings")
    print("Both displayed ID endings agree.")

    pdf = book.with_name("revised.pdf")
    insist(
        digest(pdf)
        == "586eb8d1b85dc98578bbd78833871d160574e64239cca7f9be775fd022a102e2",
        "PDF changed",
    )
    page = str((row - 2) // 32 + 1)
    fields = sheet.row_values(row - 1)[-4:-1]
    text = subprocess.check_output(
        ["pdftotext", "-f", page, "-l", page, "-layout", str(pdf), "-"]
    ).decode("utf-8")

    def letters(t):
        t = compact(unicodedata.normalize("NFKC", t)).translate(
            str.maketrans("ىآأإؤةئ", "یاااوهی")
        )
        return "".join(c for c in t if c.isalpha() and c != "ـ")

    lines = [
        i
        for i, s in enumerate(text.splitlines(), 1)
        if all(letters(v) in letters(s) for v in fields)
    ]
    insist(len(lines) == 1, "No unique three-field PDF line")
    print("Revised PDF page", page, "layout line", lines[0])


if __name__ == "__main__":
    main(Path(sys.argv[1]))

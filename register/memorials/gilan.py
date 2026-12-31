"""Check the Gilan notices offline. The source directory contains personal data."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

from bs4 import BeautifulSoup
import xlrd

from check import key, require


DIGESTS = {
    'first.xls': '093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e',
    'revised.xls': '5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78',
    '5684885.html': '920db6ed7da8e845802d9306d01660bb2789f172683961fcf22d84ccbae81c6b',
    '5685203.html': '44adc2abbb35569de929ee8fd31d24cfd016c1360c70cc23fcd817c6e24c54a7',
}

# First paragraph of each IRIB report. Word offsets start at zero and exclude the end.
PASSAGES = {
    5684885: [(12, 15), (21, 23), (23, 25), (25, 27), (27, 29), (30, 32),
              (36, 39), (42, 44), (103, 105)],
    5685203: [(9, 12), (18, 20), (20, 22), (22, 24), (25, 27), (31, 34),
              (37, 39), (92, 94)],
}


def checked(folder, name):
    data = (folder / name).read_bytes()
    require(sha256(data).hexdigest() == DIGESTS[name], "Different source file")
    return data


def extract(folder, article, day):
    html = checked(folder, f"{article}.html").decode("utf-8")
    doc = BeautifulSoup(html, "html.parser")
    timestamp = doc.select_one('meta[property="article:published_time"]')["content"]
    require(timestamp.startswith(f"2026-01-{day}"), "Unexpected date")
    words = doc.select_one(".body p").get_text(" ", strip=True).split()
    return [" ".join(words[a:b]).strip(" ،.؛«»") for a, b in PASSAGES[article]]


def national_rows(folder, name):
    book = xlrd.open_workbook(file_contents=checked(folder, name))
    sheet = book.sheet_by_index(0)
    require(sheet.row_values(0)[-4:] == ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"],
            "Unexpected column order")
    for row in range(1, sheet.nrows):
        given, surname, _, number = sheet.row_values(row)[-4:]
        yield given + " " + surname, number


def compare(names, first, revised):
    earlier = {key(n) for n, _ in first}
    old_ids = {number for _, number in first}
    added = {number for _, number in revised} - old_ids
    require(len(added) == 97, "Check editions")
    require(len(set(map(key, names))) == 8, "Duplicate name")
    counts = Counter()
    for name in names:
        norm = key(name)
        matches = [(n, i) for n, i in revised if key(n) == norm]
        if norm in earlier:
            require(matches, "First-edition name lost")
            counts["both"] += 1
        elif matches:
            require(len(matches) == 1 and matches[0][1] in added, "Check new entry")
            printed = matches[0][0]
            if printed == name:
                counts["new_exact"] += 1
            else:
                require(abs(len(printed) - len(name)) == 1 and
                        printed.replace(" ", "") == name.replace(" ", ""), "Check spelling")
                counts["new_space"] += 1
        else:
            left = [key(n) for n, _ in first if key(n).startswith(norm)]
            right = [key(n) for n, _ in revised if key(n).startswith(norm)]
            require(len(left) == 1 and left == right, "Review the longer name")
            counts["prefix_only"] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notices", type=Path)
    parser.add_argument("national", type=Path)
    args = parser.parse_args()
    first_report = extract(args.notices, 5684885, 11)
    second_report = extract(args.notices, 5685203, 12)
    require(first_report[4] == first_report[-1], "Check separate service")
    require(Counter(first_report[:-1]) == Counter(second_report), "The two notices differ")
    first = list(national_rows(args.national, "first.xls"))
    revised = list(national_rows(args.national, "revised.xls"))
    result = compare(second_report, first, revised)
    require(result == Counter(both=4, new_exact=2, new_space=1, prefix_only=1),
            "Aggregate comparison failed")
    for label, count in sorted(result.items()):
        print(label, count)


if __name__ == "__main__":
    main()

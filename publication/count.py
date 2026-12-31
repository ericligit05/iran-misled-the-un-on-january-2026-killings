"""Count records locally without printing names or identifiers.

Use Python 3.10+ with xlrd==2.0.2.
    python3 count.py first.xls revised.xls

Supply original workbooks, not exports. The first is the 1 February 2026
presidential edition, the second the 3 February government revision, also
archived from the presidency on 6 February. Exact SHA-256 hashes below.
Expected data row counts are 2,985 and 3,038. No network access is needed.
"""
import hashlib
from pathlib import Path
import sys

import xlrd

EDITION = [
    ("1 February", "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e", 2985),
    ("3 February", "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78", 3038),
]
LABELS = ["نام", "نام خانوادگی", "نام پدر", "شش رقم آخر کد ملی"]


def check(path, revision):
    label, digest, expected = EDITION[revision]
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected file for {label}")
    book = xlrd.open_workbook(file_contents=data, formatting_info=True)
    sheet = book.sheet_by_index(0)
    labels = (["ردیف"] if revision else []) + LABELS
    if book.nsheets != 1 or sheet.row_values(0) != labels or sheet.visibility:
        raise ValueError("Unexpected sheet or header")
    if any(info.hidden for info in sheet.rowinfo_map.values()):
        raise ValueError("Hidden row")
    if any(info.hidden for info in sheet.colinfo_map.values()):
        raise ValueError("Hidden column")
    count = sum(any(str(x).strip() for x in sheet.row_values(i)[-4:])
                for i in range(1, sheet.nrows))
    if count != expected or count + 1 != sheet.nrows:
        raise ValueError("Unexpected data rows")
    if revision and sheet.col_values(0)[1:] != list(range(1, count + 1)):
        raise ValueError("Unexpected sequence")
    print(f"{label}  {sheet.nrows} rows  1 header  {count} entries  {3117-count} below 3117")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 count.py first.xls revised.xls")
    for index, filename in enumerate(sys.argv[1:]):
        check(filename, index)

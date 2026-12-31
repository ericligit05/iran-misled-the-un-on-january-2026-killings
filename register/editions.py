"""Compare the President's Office and PAD publications with the national XLS files.

No cell contents, printer settings or author information are printed.
"""
import argparse
from datetime import datetime, timedelta
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from struct import unpack_from
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import xlrd
from xlrd.compdoc import CompDoc
from storage import FIRST, LATER, require

OFFICE = "dcf4a39be89c88037904181381cf8e363e1deefe94cc6083f70662cc98f0cd4d"
PAD = "39ee7bd6d2173623de326f0ccb12d21dfafa542de7889d58d478864f02561894"


def verified(path, digest):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, "The file differs from the published copy")
    return data


def xls(data):
    # Excel's SummaryInformation stores the last print, creation and save as FILETIMEs.
    file = CompDoc(data, logfile=StringIO())
    summary = file.get_named_stream("\x05SummaryInformation")
    section = unpack_from("<I", summary, 44)[0]
    times = {}
    for i in range(unpack_from("<I", summary, section + 4)[0]):
        key, start = unpack_from("<II", summary, section + 8 + 8 * i)
        if key in (11, 12, 13):
            kind, raw = unpack_from("<IQ", summary, section + start)
            require(kind == 64, "Expected a FILETIME")
            stamp = datetime(1601, 1, 1) + timedelta(microseconds=raw // 10)
            times[key] = stamp.isoformat() + "Z"
    evidence, refs = [], {}
    wb = file.get_named_stream("Workbook")
    at = 0
    while at + 4 <= len(wb):
        kind, size = unpack_from("<HH", wb, at)
        if not kind and not size:
            break
        if kind == 0x004D:  # PLS. Exclude the two-byte platform indicator.
            evidence.append(wb[at + 6:at + 4 + size])
        if kind == 0x00FD:  # LABELSST
            row, col, style, index = unpack_from("<HHHI", wb, at + 4)
            require((row, col) not in refs, "Duplicate string position")
            refs[row, col] = index
        at += 4 + size
    require(len(evidence) == 1, "Expected one printer record")
    return times, refs, evidence[0]


def xlsx(data, sheet, indices, table):
    with ZipFile(BytesIO(data)) as z:
        xml = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        props = ET.fromstring(z.read("docProps/core.xml"))
        book = ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings = ["".join(item.itertext()) for item in book]
        require(strings == table, "Different shared string table")
        metadata = {item.tag.split("}")[-1]: item.text for item in props
                    if item.tag.split("}")[-1] in {"modified", "created", "lastPrinted"}}
        fields = {}
        for cell in xml.findall(".//{*}c"):
            num = cell.find("{*}v")
            if num is None:
                continue
            require(cell.get("t") == "s", "Unexpected value type")
            key = cell.get("r")
            fields[int(key[1:]) - 1, ord(key[0]) - ord("A")] = int(num.text)
        require(fields == indices, "Changed position or index")
        require(xml.find("{*}dimension").get("ref") == "A1:D2986", "Wrong dimensions")
        for i in range(sheet.nrows):
            for j in range(sheet.ncols):
                value = strings[fields[i, j]] if (i, j) in fields else ""
                require(value == sheet.cell_value(i, j), "Different displayed value")
        duplicate_rules = [(e.get("sqref"), e[0].get("type")) for e in xml.findall("{*}conditionalFormatting")]
        require(duplicate_rules == [("B2979:B2986", "duplicateValues"), ("C2979:C2986", "duplicateValues")],
                "Review the earlier duplicate rules")
        sorts = [(e.get("ref"), e.find("{*}sortCondition").get("ref"))
                 for e in xml.findall(".//{*}sortState")]
        print_data = [z.read(fn) for fn in z.namelist() if fn.startswith("xl/printerSettings/")]
        return metadata, sorts, print_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("first_xls", "revised_xls", "presidency_xlsx", "pad_xlsx"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    first = verified(args.first_xls, FIRST)
    revised = verified(args.revised_xls, LATER)
    a, indices, original_print = xls(first)
    b, _, revised_print = xls(revised)
    workbook = xlrd.open_workbook(file_contents=first, on_demand=True)
    try:
        sheet = workbook.sheet_by_index(0)
        table = list(workbook._sharedstrings)
        require((sheet.nrows, sheet.ncols, len(table), len(indices)) == (2986, 4, 6296, 11902),
                "Unexpected national workbook")
        office, sorts, earlier = xlsx(verified(args.presidency_xlsx, OFFICE), sheet, indices, table)
        pad, other, later = xlsx(verified(args.pad_xlsx, PAD), sheet, indices, table)
    finally:
        workbook.release_resources()
    require(sorts == [("A2:C2990", "B124:B2990")] and not other, "Review stored sort")
    require(a[12] == b[12] == office["created"] == pad["created"], "Creation fields differ")
    require(pad["lastPrinted"] == a[11] and not earlier and later == [original_print]
            and original_print != revised_print, "Review print metadata")
    print("Verified 11,944 cells, 11,902 references and 6,296 shared strings per XLSX file.")
    print("Creation time in all files", a[12])
    print("XLS save times", a[13], b[13])
    print("Presidency save time and saved sort", office["modified"], *sorts[0])
    print("PAD save time", pad["modified"])
    print("PAD and first XLS print time and common settings length", a[11], len(original_print))


if __name__ == "__main__":
    main()

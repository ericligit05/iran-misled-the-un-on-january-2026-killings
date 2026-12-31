"""Read original .xls files unchanged. Print only aggregate values. Requires xlrd 2.0.2."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import xlrd

FIRST = "093c2500e9b8fec98773413ef83fe4d6770868beac55e58453e57493eb12292e"
MIRROR = "141c5b39ae51021ac379c879b1495e2ec0515ab0d620b15f519d923a75ab5bf3"
LATER = "5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78"


def require(test, label):
    if not test:
        raise ValueError(label)


def read(path, accepted):
    data = path.read_bytes()
    require(sha256(data).hexdigest() in accepted, "Unexpected edition")
    book = xlrd.open_workbook(file_contents=data, formatting_info=True, on_demand=True)
    try:
        require(book.nsheets == 1, "Expected a single worksheet")
        sheet = book.sheet_by_index(0)
        require(sheet.cell_value(0, sheet.ncols - 1) == "شش رقم آخر کد ملی", "Header changed")
        cells = sheet.col_values(sheet.ncols - 1, start_rowx=1)
        require(all(isinstance(v,str) and re.fullmatch(r"0000[0-9]{6}",v) for v in cells),
                "Unexpected ending representation")
        table = book._sharedstrings  # xlrd preserves the file's shared string order.
        require(len(table) == len(set(table)), "Shared strings are ambiguous")
        ids = set(cells)
        stored = [s for s in table if s in ids]
        require(set(stored) == ids, "Unmatched displayed string")
        names = [tuple(sheet.row_values(i)[-4:-1]) for i in range(1, sheet.nrows)]
        parents = []
        if sheet.ncols == 5:
            for row in range(1, sheet.nrows):
                formats = [book.xf_list[sheet.cell_xf_index(row, col)]
                           for col in range(5)]
                require(formats[-1].format_key == 49, "ID is not formatted as text")
                parents.append(tuple(cell.parent_style_index for cell in formats))
            for label, index in (("Normal", 0), ("Normal 3", 57)):
                require(book.style_name_map[label][1] == index, "Unexpected parent style")
        return cells, stored, list(table), names, parents
    finally:
        book.release_resources()


def interleaved(table, names, cells):
    """A single-use name field immediately precedes the ID on the same row."""
    frequency = Counter(v for fields in names for v in fields if v)
    index = {value: position for position, value in enumerate(table)}
    matches = []
    for fields, cell in zip(names, cells):
        pos = index[cell]
        if pos and table[pos - 1] in fields and frequency[table[pos - 1]] == 1:
            matches.append((cell, table[pos - 1]))
    return matches


def evaluate(first, revised):
    old, old_sst, original_table, first_names, _ = first
    rows, sst, table, names, parents = revised
    retained = set(old) & set(rows)
    additions = set(rows) - set(old)
    require(len(rows) == len(set(rows)), "Revised values repeat")
    require(rows == sorted(rows), "Revised order changed")
    require(len(retained) == 2941 and len(additions) == 97, "Population changed")
    require([s for s in old_sst if s in retained] == sst[:len(retained)],
            "Old order was not retained")
    added_rows = [s for s in rows if s in additions]
    require(sst[len(retained):] == added_rows, "Addition order changed")
    # Excel stores distinct strings once, independently of the visible row order.
    survivors = set(original_table).intersection(table)
    prefix = [term for term in original_table if term in survivors]
    require(len(prefix) == 3624 and table[:len(prefix)] == prefix,
            "Earlier strings changed order")
    links = interleaved(table, names, rows)
    require(not interleaved(original_table, first_names, old), "First-edition control failed")
    require(len(links) == 15 and all(cell in additions for cell, _ in links),
            "Name field and ID order changed")
    before = dict(links)
    block = []
    for cell in added_rows:
        if cell in before:
            block.append(before[cell])
        block.append(cell)
    require(len(block) == 112 and table[len(prefix):len(prefix)+len(block)] == block,
            "New strings do not follow the preserved text")
    ordinary, distinct = (0, 0, 0, 0, 0), (0, 57, 57, 57, 57)
    require(len(parents) == len(rows), "Incomplete style data")
    patterns = Counter((cell in additions, style) for cell, style in zip(rows, parents))
    require(patterns == {(False, ordinary): 2941, (True, ordinary): 2, (True, distinct): 95},
            "Cell styles changed")
    anchor = old[-1]
    require(old.count(anchor) == 1 and old_sst[-1] == anchor, "Anchor changed")
    above = sum(value > anchor for value in old)
    require(above == 1293, "The last row is not the maximum")
    require(sum(value > added_rows[-1] for value in old) == above, "Earlier values inside the run")
    require(int(added_rows[0]) - int(anchor) == 2, "Unexpected start of run")
    require(int(added_rows[-1]) - int(anchor) == 104, "Unexpected end of run")
    pos = rows.index(anchor)
    require(rows[pos+1:pos+1+len(additions)] == added_rows, "Group is not contiguous")
    ranks = {s:i for i,s in enumerate(sst)}
    adjacent = [i for i,(a,b) in enumerate(zip(rows,rows[1:])) if ranks[b] == ranks[a]+1]
    require(adjacent == list(range(pos,pos+len(additions))), "Run control failed")
    steps = Counter(int(b)-int(a) for a,b in zip(added_rows,added_rows[1:]))
    return dict(earlier_strings_in_order=len(prefix), following_strings=len(block),
                single_use_name_fields=len(links), distinct_style_rows=patterns[True, distinct],
                original_rows=len(old), revised_rows=len(rows), retained_strings=len(retained),
                added_strings=len(additions), original_rows_above_last_entry=above,
                same_order_pairs_in_run=len(adjacent),
                other_pairs_tested=len(rows)-1-len(adjacent), other_matching_pairs=0,
                increment_frequencies=dict(sorted(steps.items())),
                first_increment_above_anchor=int(added_rows[0])-int(anchor),
                last_increment_above_anchor=int(added_rows[-1])-int(anchor))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("revised", type=Path)
    args = parser.parse_args()
    result = evaluate(read(args.first,{FIRST,MIRROR}),read(args.revised,{LATER}))
    for name,value in result.items():
        print(name, value, sep="\t")

"""Check every field in the two editions of the 3 February publication."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

import pypdf
import xlrd


def check(condition, label):
    if not condition:
        raise ValueError(label)

def table(path):
    wb = xlrd.open_workbook(str(path))
    check(wb.nsheets == 1, 'unexpected sheet count')
    s = wb.sheet_by_index(0)
    return [[(c.ctype, c.value) for c in s.row(i)] for i in range(s.nrows)]

def cmap(font):
    # The two embedded Unicode maps use bfchar and bfrange entries.
    raw = font['/ToUnicode'].get_data().decode('ascii')
    out = {}
    for kind, block in re.findall(r'begin(bfchar|bfrange)(.*?)end\1', raw, re.S):
        for line in block.strip().splitlines():
            h = re.findall(r'<([0-9A-Fa-f]+)>', line)
            start = int(h[0],16)
            if kind == 'bfchar':
                vals = h[1:]
            else:
                n = int(h[1],16) - start + 1
                vals = h[2:] if '[' in line else ['%04X'%(int(h[2],16)+i) for i in range(n)]
                check(len(vals) == n, 'CMap range')
            for i, val in enumerate(vals):
                out[start+i] = bytes.fromhex(val).decode('utf-16be')
    return out

def tight(s):
    return ''.join(s.split())

def compare_pdf(path, rows):
    # Interpret only the verified structure of this PDF. Never execute embedded actions.
    pdf = pypdf.PdfReader(path)
    check(len(pdf.pages) == 95, 'page count')
    totals = Counter()
    seq = 0
    for page, p in enumerate(pdf.pages, 1):
        fonts = p['/Resources']['/Font']
        mappings = {k:cmap(fonts[k]) for k in ['/F1','/F3']}
        lines = defaultdict(dict)
        stream = p.get_contents().get_data().decode('latin1')
        blocks = re.findall(r'\bBT\b(.*?)\bET\b',stream,re.S)
        check(len(blocks) == stream.count('BT') == stream.count('ET') == stream.count('Tm'), 'text blocks')
        ft = None
        for b in blocks:
            f = re.findall(r'(/F\d+) [0-9.]+ Tf',b)
            if f: ft = f[-1]
            x, y = map(float, re.search(r'1 0 0 1 ([0-9.]+) ([0-9.]+) Tm', b).groups())
            if ft == '/F2':
                value = ''.join(re.findall(r'\(([0-9]+)\)',b))
                check(value and b.count('TJ')==1 and 'Tj' not in b, 'number parsing')
            else:
                codes = re.findall(r'<([0-9a-fA-F]{4})>\s*Tj', b)
                check(codes and len(codes) == b.count('Tj') and 'TJ' not in b, 'glyph count')
                # Right-to-left reading order reverses the glyphs, never the letters
                # inside a single ligature. The PDF maps one glyph to up to 3 letters.
                value = ''.join(mappings[ft][int(code,16)] for code in reversed(codes))
            # Some numbers use a slightly raised baseline, within the same 20.4 point row.
            y = round((y - 720.36) / 20.4)
            column = 0 if x>490 else 1 if x>412 else 2 if x>280 else 3 if x>206 else 4
            check(column not in lines[y], 'column alignment')
            lines[y][column] = value
        for line, (_,cells) in enumerate(sorted(lines.items(),reverse=True)):
            if line:
                seq += 1
                check(int(cells[0]) == rows[seq][0][1] == seq, 'sequence mismatch')
                totals['numbered rows'] += 1
            else:
                check(cells[0]=='ردیف', 'header mismatch')
                totals['header rows'] += 1
            for j in range(1,5):
                a = rows[seq if line else 0][j][1]
                b = cells.get(j,'')
                if line:
                    totals[['', 'given name fields', 'family name fields', 'father name fields', 'masked digit fields'][j]] += 1
                    if not a: totals['empty text fields'] += 1
                check(a==b if j==4 and line else tight(a)==tight(b), 'cell mismatch page %d column %d'%(page,j+1))
    check(seq==len(rows)-1,'PDF row count')
    return dict(totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Folder containing revised.xls and revised.pdf")
    folder = parser.parse_args().directory
    known = {'revised.xls': '5edb85fd66354626151e0268023ccc07f14ea33f664137c8cbfd90b104993f78', 'revised.pdf': '586eb8d1b85dc98578bbd78833871d160574e64239cca7f9be775fd022a102e2'}
    for filename, digest in known.items():
        check(sha256((folder / filename).read_bytes()).hexdigest() == digest,
              "Unexpected edition or altered file: " + filename)
    rows = table(folder / "revised.xls")
    check(len(rows) == 3039 and all(len(row) == 5 for row in rows), "Unexpected workbook dimensions")
    result = compare_pdf(folder / "revised.pdf", rows)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

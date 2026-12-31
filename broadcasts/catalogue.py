"""Recount the published tables or regenerate them from the two source snapshots."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile

HERE = Path(__file__).resolve().parent
CAT = 'a287aaac238c54abf195c79fd76de2ac6df875351283b0dce7853cb1617a02fa'
TR = '83f9a034a2e63408a42ac5b97413d80eb6f4cd4ae7606f332c44696b09826ec1'
FIELDS = ('date','channel','programmes','clips','both','variable_only','fixed_30s_only','neither')
TOWNS = (r'ن[یي]?شابور', r'چناران', r'شاند[یي]ز')
NATIONAL = r'سبز\s*قبا.{0,300}?چندین\s*شهید\s*و\s*چند\s*(?:ین|ده)\s*کشته'


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Snapshot differs from the recorded file {path.name}')


def csv_bytes(rows):
    out = io.StringIO()
    csv.writer(out, lineterminator='\n').writerows(rows)
    return out.getvalue().encode('utf8')


def rebuild(cat, tr):
    check(cat, CAT)
    check(tr, TR)
    entries = {}
    for line in cat.read_text(encoding='utf8').splitlines():
        item = json.loads(line)
        e = item['eid']
        if e in entries or item['clip'] not in ('true','false'):
            raise ValueError(f'Duplicate ID or invalid type {e}')
        entries[e] = item
    found = defaultdict(set)
    # Look separately at programmes listed between the two regional bulletins.
    between = {e for e, r in entries.items() if r['ch'] == 'khorasanrazavi'
               and r['clip'] == 'false'
               and '2026-01-10T13:30:37' < r['start'] < '2026-01-10T16:00:00'}
    print('Other programmes starting between the editions', sorted(between))
    hits = set()
    folders = set()
    between_hits = []
    with tarfile.open(tr, 'r|gz') as stream:
        for member in stream:
            # No extraction. Ignore filesystem sidecars and unrelated runs.
            m = re.fullmatch(r'trx/([^./][^/]*)/([^./][^/]*_(0x[0-9a-f]+))\.txt',member.name)
            if not member.isfile() or not m or m[3] not in entries:
                continue
            folder, key, e = m.groups()
            folders.add(folder)
            row = entries[e]
            if key != row['id']:
                raise ValueError(f'Different channel or time for {e}')
            data = stream.extractfile(member).read().decode('utf8')
            lines = re.findall(r'^\[\d+:\d{2}\][ \t]*(\S.*)$',data,re.MULTILINE)
            if not lines:
                continue
            found[e].add(folder)
            s = ' '.join(lines).replace('\u200c',' ').translate(str.maketrans('يك','یک'))
            s = re.sub(r'\s+', ' ', s)
            if e in between:
                labels = [*TOWNS, r'تربت\s*جام']
                between_hits.append((e, folder, sum(bool(re.search(p, s)) for p in labels)))
            ch, date = row['ch'], row['start'][:10]
            if ch == 'khorasanrazavi' and date == '2026-01-10' and all(re.search(p,s) for p in TOWNS):
                hits.add((date, row['start'][11:], ch, e, 'towns'))
            if ch in {'irinn','tv1','tv2','tv3'} and date in {'2026-01-09','2026-01-10'} and re.search(NATIONAL,s):
                hits.add((date, row['start'][11:], ch, e, 'shrine'))
    # The archive digest fixes the two directory names and their lexical order.
    fixed, variable = sorted(folders)
    labels = {fixed: 'fixed_30s', variable: 'variable'}
    for e, folder, n in between_hits:
        print(e, labels[folder], 'towns detected out of four', n)
    counts = defaultdict(Counter)
    for e,row in entries.items():
        c = counts[(row['start'][:10],row['ch'])]
        if row['clip']=='true':
            c['clips'] += 1
            if found[e]:
                raise ValueError(f'Unexpected text for clip {e}')
            continue
        c['programmes'] += 1
        modes = found[e]
        if len(modes) == 2:
            c['both'] += 1
        elif modes:
            c[labels[next(iter(modes))]+'_only'] += 1
        else:
            c['neither'] += 1
    main = [FIELDS] + [[*k,*(c[f] for f in FIELDS[2:])] for k,c in sorted(counts.items())]
    candidates = [('date','start','channel','episode','search')] + sorted(hits)
    return {'catalogue.csv':csv_bytes(main), 'matches.csv':csv_bytes(candidates)}


def summarize(root):
    with (root/'catalogue.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    if len({(r['date'],r['channel']) for r in rows}) != len(rows):
        raise ValueError('Duplicate channel and date')
    for r in rows:
        vals = [int(r[k]) for k in FIELDS[2:]]
        if min(vals)<0 or sum(vals[2:])!=vals[0]:
            raise ValueError('Inconsistent programme totals')
    for select, subset in [('All',rows), ('Razavi Khorasan', [r for r in rows if r['channel']=='khorasanrazavi'])]:
        count = {k:sum(int(r[k]) for r in subset) for k in FIELDS[2:]}
        print(select, 'descriptors', len({r['channel'] for r in subset}), 'all entries',
              count['programmes']+count['clips'], 'programmes with timed text',
              count['programmes']-count['neither'], count)
    with (root/'matches.csv').open(encoding='utf8',newline='') as f:
        print('Candidates by search',dict(Counter(r['search'] for r in csv.DictReader(f))))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inputs',nargs=2,type=Path,metavar=('LISTING','TRANSCRIPTS'))
    p.add_argument('--write',type=Path,help='Write rebuilt CSVs to a new directory')
    a=p.parse_args()
    if a.write and not a.inputs:
        p.error('--write requires --inputs')
    if a.inputs:
        data = rebuild(*a.inputs)
        if a.write:
            a.write.mkdir(parents=True,exist_ok=False)
        for name,payload in data.items():
            if a.write:
                (a.write/name).write_bytes(payload)
            elif (HERE/name).read_bytes()!=payload:
                raise ValueError(f'Regenerated rows differ in {name}')
    summarize(a.write or HERE)

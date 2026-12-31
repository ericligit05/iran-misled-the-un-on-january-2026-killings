"""Check the published evidence, summarize the repeat matches and total the four clauses."""
import argparse
import re
from html import unescape
from collections import defaultdict, Counter
from pathlib import Path
from statistics import median
from recover import rows, check
from catalogue import summarize, HERE


def require(value,message):
    if not value:
        raise ValueError(message)


def written_report(path, towns):
    """Read the four printed death clauses from the hashed IRIB article."""
    # Line numbers refer to the preserved HTML. The lead is on line 45.
    text = path.read_text(encoding='utf-8').splitlines()
    def line(n):
        plain = unescape(re.sub(r'<[^>]*>', '', text[n-1])).replace('\u200c', ' ')
        return ' '.join(plain.split())

    locations = [
        ('Neyshabur', 'شهرستان نیشابور', 45, 48),
        ('Chenaran', 'در چناران', 50, 54),
        ('Torbat-e Jam', 'در تربت جام', 56, 58),
        ('Shandiz', 'در شاندیز', 60, 61),
    ]
    for row, (town, mention, start, end) in zip(towns, locations):
        require(row['town'] == town and mention in line(start), 'Location mismatch for ' + town)
        sentence = line(end)
        match = re.match(r'(?:در این درگیری ها|همچنین) (\d+|سه) نفر از (.+?) (?:نیز |هم |از جمله |فوت )', sentence)
        require(match and ('کشته شدند' in sentence or 'فوت شده اند' in sentence),
                'Missing death clause for ' + town)
        quantity, description = match.groups()
        count = 3 if quantity == 'سه' else int(quantity)
        require(count == int(row['print_n']) and description == row['print_description'],
                'Printed clause mismatch for ' + town)
    require('نفر چهارم وضعیت جسمی وخیمی دارد' in line(61), 'Missing fourth person')
    print('IRIB article checked against four rows and fourth-person clause')


def reports():
    national=[r for r in rows('captures.csv') if r['kind']=='national']
    ids={r['episode'] for r in national}
    refs={'0x16b63920':2238, '0x16b63cb3':2164}
    align=defaultdict(dict)
    for row in rows('alignment.csv'):
        key=row['ref'],row['candidate']
        start=int(row['ref_start_s'])
        require(key[0] in refs and key[1] in ids and key[0]!=key[1],'Invalid alignment keys')
        require(start not in align[key],'Duplicate block')
        score,shift=float(row['peak']),float(row['offset_s'])
        require(-1<=score<=1 and abs(float(row['candidate_start_s'])-start-shift)<.0001,'Invalid match')
        align[key][start]=(score,shift)
    totals=Counter()
    for row in national:
        e=row['episode']
        scores={}
        offsets={}
        for ref,base in refs.items():
            if e==ref:
                continue
            blocks=align[ref,e]
            require(set(blocks)==set(range(base,base+60,4)),'Missing block')
            scores[ref]=median(x[0] for x in blocks.values())
            offsets[ref]=[x[1] for x in blocks.values()]
        if e in refs:
            winner=e
            scores[e]=1.0
            offsets[e]=[0.]
        else:
            winner=max(scores,key=scores.get)
        lo=min(scores.values())
        shifted=offsets[winner]
        spread=max(shifted)-min(shifted)
        pos=refs[winner]+median(shifted)
        totals[winner]+=1
        print(e,winner,f'{int(pos//60):02}:{pos%60:04.1f}',
              f'{scores[winner]:.4f}', f'{lo:.4f}', f'{spread:.5f}')
    print('Occurrences including references',dict(totals))


def main(media):
    for line in (HERE/'evidence.sha256').read_text().splitlines():
        h,path=line.split('  ',1)
        check(HERE/path,h)
    cap=rows('captures.csv')
    by_file={r['filename']:r for r in cap}
    require(set(r['episode'] for r in cap if r['kind']!='context')==set(r['episode'] for r in rows('matches.csv')),'Episode list mismatch')
    for f in rows('frames.csv'):
        check(HERE/f['png'],f['sha256'])
        item=by_file[f['parent']]
        require(abs(float(item['base_s'])+float(f['seek_s'])-float(f['programme_s']))<.001,'Wrong frame time')
    if media:
        for r in cap:
            check(media/r['filename'],r['mp4_sha256'])
            for ext,field in [('detail','detail'),('m3u8','master'),('media','playlist')]:
                check(media/(r['episode']+'.'+ext),r[field+'_sha256'])
        for r in rows('sources.csv'):
            check(media/r['file'],r['sha256'])
        for r in rows('segments.csv'):
            check(media/r['episode']/(r['sequence']+'.ts'),r['sha256'])
    towns=rows('towns.csv')
    require(len(towns)==len({r['town'] for r in towns})==4,'Unexpected towns')
    if media:
        written_report(media/'irib.html',towns)
    for r in towns:
        require(r['print_n']==r['early_n']==r['late_n'],'Counts differ between editions')
    print('Selected death clauses per edition',sum(int(r['early_n']) for r in towns))
    summarize(HERE)
    print('Candidate, closer reference, start, median peak, alternative median, offset range in seconds')
    reports()


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--media',type=Path,help='Also verify all retained source files')
    main(p.parse_args().media)

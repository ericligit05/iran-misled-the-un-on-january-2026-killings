"""Summarize or verify the numerical comparison without reading graphic footage."""
import argparse, csv, hashlib, statistics, collections
from pathlib import Path

HERE=Path(__file__).resolve().parent

def read(file):
    with file.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for x in iter(lambda:f.read(1<<20),b''):h.update(x)
    return h.hexdigest()

def verify(csv_path):
    g=collections.defaultdict(list)
    for r in read(csv_path):
        label=r['target']
        n=int(r['length_s'])
        peak=float(r['peak'])
        t=float(r['target_s'])
        pos=float(r['source_s'])
        if r['source']!=('Post' if label in {'IRINN','One','Tehran','Clip','Two'} else 'Mehr'):
            raise ValueError('Incorrect source for '+label)
        if n!=(2 if r['source']=='Post' else 1):raise ValueError('Incorrect duration for '+label)
        if not -1<=peak<=1 or pos!=len(g[label])*n or t<0:raise ValueError('Invalid measurements for '+label)
        g[label].append((peak,t-pos,pos))
    names={'IRINN','One','Two','Tehran','Clip','Earlier','National','Regional','Morning'}
    if set(g)!=names:raise ValueError('Expected nine recording pairs')
    for label,pairs in g.items():
        if len(pairs)!=(122 if label in {'Earlier','National','Regional','Morning'} else 62): raise ValueError('Missing blocks')
        corr=[c for c,_,_ in pairs]
        offsets=[o for _,o,_ in pairs]
        print(label,'blocks',len(corr),'median',round(statistics.median(corr),5),
              'minimum',min(corr),'blocks over 0.60',sum(x>.6 for x in corr))
        if label in {'IRINN','One','Tehran','Clip'}:
            if label=='Clip':
                offsets=offsets[:60]
                print('  first 60 blocks only, shorter recording')
            if max(offsets)-min(offsets)>.004:raise ValueError('Offsets diverge for '+label)
            print('  median position of first second',round(statistics.median(offsets),5),
                  'offset spread',round(max(offsets)-min(offsets),5))
        else:
            print('  high peaks by offset, rounded to 0.01 s',
                  collections.Counter(round(o,2) for c,o,_ in pairs if c>.6).most_common(10))
    strong={k:{s for c,o,s in pairs if c>.6} for k,pairs in g.items()}
    if not strong['National']==strong['Regional'] or len(strong['National'])!=24:raise ValueError('Different police passages')
    if strong['Morning']!=strong['National']-{67.0}:raise ValueError('Different morning match')
    if len(strong['Two'])!=16 or len(strong['Earlier'])!=62:raise ValueError('Different edited versions')
    for label in ['Earlier','National','Morning','Regional']:
        def offset(low,high):
            return statistics.median(o for c,o,s in g[label] if low<=s<high)
        change=offset(25,31)-offset(38,43)
        peaks=[c for c,o,s in g[label] if 31<=s<38]
        print(label,'duration removed in seconds',round(change+1.e-12,2),'intervening peaks',min(peaks),max(peaks))
        if label=='Earlier':
            if abs(change)>.001 or min(peaks)<.948:raise ValueError('Short comparator changed')
        elif abs(change-6.7014)>.001 or max(peaks)>.358:
            raise ValueError('Different break between matched passages')
    print('All block tables have the expected structure.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recordings',type=Path,help='Complete controlled source manifest')
    args=parser.parse_args()
    for s in (HERE/'data.sha256').read_text().splitlines():
        h,name=s.split('  ',1)
        if digest(HERE/name)!=h:raise ValueError('Digest mismatch for '+name)
    if args.recordings:
        args.recordings=args.recordings.resolve()
        sources=read(args.recordings)
        expected={r['label']:r['SHA256'] for r in read(HERE/'sources.csv')}
        got={}
        for r in sources:
            p=args.recordings.parent.parent/r['file']
            h=digest(p)
            if h!=r['SHA256']:raise ValueError('Different underlying file for '+r['label'])
            got[r['label']]=h
        if any(got.get(k)!=v for k,v in expected.items()):raise ValueError('Missing source or mismatch')
        print('All retained source copies checked.')
    verify(HERE/'correlation.csv')
    selected=[r for r in read(HERE/'picture.csv') if 1636.50<=float(r['channel_two_s'])<=1640.25]
    if len(selected)!=16:raise ValueError('Missing picture samples')
    offsets=collections.Counter(float(r['channel_two_s'])-float(r['irinn_s']) for r in selected)
    print('Picture offsets during the police introduction',dict(offsets))
    if offsets[30.5]!=15:raise ValueError('Different picture alignment')

"""Locate descriptions of the ammunition, police statements and terms for firing in two frozen archives."""
from pathlib import Path
import hashlib, re, json, tarfile, argparse, csv, sys

LISTING='a287aaac238c54abf195c79fd76de2ac6df875351283b0dce7853cb1617a02fa'
ARCHIVE='83f9a034a2e63408a42ac5b97413d80eb6f4cd4ae7606f332c44696b09826ec1'
QUERIES = {
    'losses': r'(?:خسار(?:ت|ات) جانی بیشتر.{0,24}تلفات بیشتر|تلفات بیشتر.{0,65}جراح)',
    'reintroduction': r'پلیس این ?جا.{0,38}جنای(?:ا)?ت.{0,8}تروریست.{0,90}اصابت.{0,27}شکاری',
    'firearms': r'رعایت قانون.{0,4}کارگیری.{0,5}سلا.{0,45}زمین ?گیر',
    'local account':r'بانک تجارت.{0,550}(?:چهار نفر ما|چهار نفرمون)',
}
def norm(s):
    return ' '.join(s.translate(str.maketrans('يكئأإآؤة\u200c','یکیاااوه ')).split())

def search(listing, archive):
    for f,h in ((listing,LISTING),(archive,ARCHIVE)):
        if hashlib.sha256(f.read_bytes()).hexdigest()!=h:
            raise ValueError('Different source '+f.name)
    cat={}
    for line in listing.read_text(encoding='utf8').splitlines():
        r=json.loads(line)
        if r['eid'] in cat: raise ValueError('Duplicate episode')
        cat[r['eid']]=r
    slots={}
    processed=set()
    extended=set()
    dates=set()
    hits=[]
    folders=set()
    with tarfile.open(archive, 'r|gz') as tar:
        for file in tar:
            m=re.fullmatch(r'trx/([^./][^/]*)/([^./][^/]*_(0x[0-9a-f]+))[.]txt',file.name)
            if not file.isfile() or not m:continue
            folder,stem,eid=m.groups()
            folders.add(folder)
            ch,date,clock,_=stem.split('_')
            if eid in cat and cat[eid]['id']!=stem: raise ValueError('Different date or channel')
            s=tar.extractfile(file).read().decode('utf8')
            lines=re.findall(r'^\[(\d+:\d\d)\][ \t]*(\S.*)$',s,re.M)
            if not lines:continue
            slot = (ch, date, clock)
            if slots.setdefault(eid, slot) != slot:
                raise ValueError('Inconsistent slot for ' + eid)
            if eid in cat: processed.add(eid)
            else:
                extended.add(eid)
                dates.add(date)
            body=''
            starts=[]
            for stamp,text in lines:
                starts.append((len(body),stamp))
                body+=norm(text)+' '
            for key,p in QUERIES.items():
                h=re.search(p,body)
                if h:
                    stamp=max(x for x in starts if x[0]<=h.start())[1]
                    hits.append((key,date,clock,ch,eid,folder,stamp))
    unique_slots = set(slots.values())
    print('Search coverage:', len(slots), 'identifiers,', len(unique_slots),
          'channel and start combinations,', len({ch for ch, _, _ in unique_slots}),
          'channels,', len({day for _, day, _ in unique_slots}), 'dates', file=sys.stderr)
    programmes={e for e,r in cat.items() if r['clip']=='false'}
    if processed-programmes: raise ValueError('Unexpected clip transcript')
    print('Programme IDs in the listing',len(programmes),'with timed text',len(processed),
          'without timed text',len(programmes-processed),'additional programme IDs with text outside the listing',len(extended),file=sys.stderr)
    print('Separate clip entries',len(cat)-len(programmes),file=sys.stderr)
    print('Other sampled dates',min(dates),max(dates),len(dates),'days with text',file=sys.stderr)
    jan9={'atrak','baran','esfahan','eshragh','fars','khavaran','khorasanrazavi','noor','tehran'}
    for ch in sorted(jan9):
        selected={e for e in programmes if cat[e]['ch']==ch and cat[e]['start'][:10]=='2026-01-09'}
        print('9 January',ch,'listed',len(selected),'without transcripts',len(selected-processed),file=sys.stderr)
    # The archive digest fixes the two directory names and their lexical order.
    fixed, variable = sorted(folders)
    labels = {fixed: 'fixed_30s', variable: 'variable'}
    return sorted((*fields, labels[folder], stamp) for *fields, folder, stamp in hits)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('listing',type=Path)
    ap.add_argument('archive',type=Path)
    args=ap.parse_args()
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['query','date','time','channel','episode','transcript_set','chunk_start'])
    out.writerows(search(args.listing,args.archive))

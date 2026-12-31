"""Check released data, source labels, links and the numerical claims in the text."""
from pathlib import Path
from hashlib import sha256
from statistics import median
import csv, re

root=Path(__file__).resolve().parent

def require(test,message):
    if not test:raise ValueError(message)

def read(name):
    with (root/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def check():
    files={}
    for line in (root/'data.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        require(name not in files and (root/name).resolve().is_relative_to(root),'Invalid digest list')
        require(sha256((root/name).read_bytes()).hexdigest()==digest,'File mismatch '+name)
        files[name]=digest
    require(len([x for x in files if x.endswith('.csv')])==9,'Data tables missing')
    for name in root.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',name.read_text()):
            if link.startswith('https://'):continue
            local=link.split('#')[0]
            require((root/local).is_file(),'Missing file '+local)
            if local.endswith('.png'):require(local in files,'Unverified picture '+local)
    for name,n in [('sources.csv',38),('dezful-sources.csv',7)]:
        rows=read(name)
        require(len(rows)==len(set(r['label'] for r in rows))==n,'Duplicate or missing source')
        require(all(re.fullmatch('[0-9a-f]{64}',r.get('sha256',r.get('SHA256'))) for r in rows),'Malformed digest')
    programmes=read('programmes.csv')
    require(len(programmes)==len(set(r['metadata_sha256'] for r in programmes))==13,'Programme list')
    require(sum(len(r['labels'].split()) for r in programmes)==17,'Excerpt labels')
    require(sum(r['series_title']=='همشاگردی سلام' for r in programmes)==2,'Education programmes')
    r=read('measurements.csv')
    require(len(r)==407,'Unexpected number of measurements')
    for a,b,n,g,x,offset,tol in [('Previous','Paper',92,78,7411,-.81875,.00001),
                                  ('Chief','Rebroadcast',170,154,668,3.822,.0023),
                                  ('Report','Provincial',65,58,1458,-496.24475,.0012),
                                  ('Phone','Repeat',80,0,0,0,0)]:
        rows=[v for v in r if v['source']==a and v['target']==b]
        hit=[v for v in rows if float(v['peak'])>=.60]
        require(len(rows)==n and len(hit)==g,'Count mismatch '+b)
        require([float(v['source_s']) for v in hit]==list(range(x,x+2*g,2)),'Discontinuity '+b)
        if not hit:
            require(max(float(v['peak']) for v in rows)==.30106,'Unexpected repeated sound')
        for i,v in enumerate(hit):
            expected=-495.6435 if b=='Provincial' and i>=47 else offset
            require(abs(float(v['target_s'])-float(v['source_s'])-expected)<=tol,'Displacement '+b)
        if b=='Rebroadcast':require(round(median(float(v['peak']) for v in hit),3)==.952,'Median')
    images=read('pictures.csv')
    require([int(v['source_s']) for v in images]==list(range(1458,1574)),'Film sample positions')
    focal=[v for v in images if 1516<=int(v['source_s'])<1537]
    require(len(focal)==21 and all(v['near_s']==v['best_s'] for v in focal),'Image alignment')
    require(sum(float(v['best_correlation'])>.85 for v in focal)==18,'Image strength')
    require(round(median(float(v['best_correlation']) for v in focal),3)==.986,'Image median')
    require(max(float(v['control_correlation']) for v in focal)<.547,'Control score')
    z=read('dezful.csv')
    require(len(z)==488,'Dezful count')
    for label in ['Earlier','National','Regional','Morning']:
        rows={int(float(v['source_s'])):v for v in z if v['target']==label}
        def displacement(first):
            require(all(float(rows[i]['peak'])>=.6 for i in range(first,first+4)),'Weak edit boundary')
            return median(float(rows[i]['target_s'])-i for i in range(first,first+4))
        delta=displacement(27)-displacement(38)
        require(abs(delta-(0 if label=='Earlier' else 6.70))<.004,'Incorrect omission '+label)
        require(all((float(rows[i]['peak'])>=.6)==(label=='Earlier') for i in range(31,38)),'Inner match')
    p=read('phrases.csv')
    require(len(p)==9 and len(set((r['label'],r['from']) for r in p))==9,'Missing extracts')
    for q,n in [('کنجکاوی',0),('هر منظور دیگری',0),('تفکیک لازم',0),('جنگ دوازده روزه',2),
                ('تخریبگران مسلح',3),('برخورد قاطع',5),('خون جان‌باختگان',1)]:
        require(sum(int(r[q]) for r in p)==n,'Phrase count '+q)
    e=read('early.csv')
    require(len(e)==len(set(t['sequence'] for t in e))==23,'Caption sample count')
    require([int(t['sample_s'].split('.')[0]) for t in e if t['retained']=='1']==[1014,1024,1034,1044],'Timing')
    s=read('search.csv')
    require({x['transcript_set']:int(x['files_with_timed_lines']) for x in s}=={'fixed_30s':3134,'variable':1940,'other':48},'Transcript counts')
    require(sum(int(x[c]) for x in s for c in list(x)[2:])==669,'Search count')
    print('Verified',len(files),'files including',sum(k.endswith('.png') for k in files),'pictures, 45 source entries, 895 sound comparisons, nine extracts and 23 samples.')

if __name__=='__main__':check()

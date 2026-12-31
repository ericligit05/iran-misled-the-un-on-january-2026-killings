"""Check the specified Persian phrases within the saved notices, independently of the audio."""
import argparse,csv,hashlib,re,sys
from pathlib import Path
from lxml import html

def flat(s):
    t=s.translate(str.maketrans('يكآإأؤئ۱۲','یکاااوی12'))
    t=t.replace('دوازده','12')
    return re.sub(r'[^ء-ی0-9]|[ً-ٟـ]','',t)

# Inclusive positions among the nonempty visible text nodes of the saved pages.
# Multiple nodes on the same page can belong to a single original statement.
spans=[('post_high',7,22),('high',201,206),('post_police',7,7),
       ('sms',120,120),('sms',121,121),('state1',139,141),('state2',46,50),
       ('state3',44,51),('guard',48,50)]
phrases=['جنگ دوازده روزه','تخریبگران مسلح','آموزش دیده','خانواده','نوجوان','والدین','فرزندان',
         'کنجکاوی','هر منظور دیگری','تفکیک لازم','مماشات','کشته سازی','برخورد قاطع','خون جان‌باختگان','طراحان آن']
def run(index):
    labels={r['label']:r for r in csv.DictReader(index.open())}
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['label','from','to']+phrases)
    for label,a,b in spans:
        r=labels[label]
        p=index.parent.parent/r['file']
        data=p.read_bytes()
        if hashlib.sha256(data).hexdigest()!=r['sha256']:raise ValueError('Changed file for '+label)
        h=html.fromstring(data.decode('utf8'))
        for node in h.xpath('//script|//style|//noscript|//svg'):node.drop_tree()
        lines=[' '.join(x.split()) for x in h.xpath('//text()') if x.strip()]
        # Exclude a related-stories panel inside the later council article.
        omit={46,47,48} if label=='state3' else set()
        z=flat(' '.join(lines[k-1] for k in range(a,b+1) if k not in omit))
        if len(z)<90:raise ValueError('Excerpt too short in '+label)
        writer.writerow([label,a,b]+[int(flat(q) in z) for q in phrases])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('index',type=Path)
    run(p.parse_args().index.resolve())

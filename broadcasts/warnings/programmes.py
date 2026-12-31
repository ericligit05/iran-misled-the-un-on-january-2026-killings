"""Check programme continuity, recording dates and the attribution of the national interview."""
from pathlib import Path
import csv, json, hashlib, argparse, sys
from lxml import html

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(ok,text):
    if not ok:raise ValueError(text)

def run(folder):
    recorded=list(csv.DictReader((folder/'recordings.csv').open()))
    data={r['label']:r for r in csv.DictReader((folder/'sources.csv').open())}
    labels={}
    detail={}
    for r in recorded:
        label=r['label']
        if label=='Previous':continue
        path=folder.parent/r['file']
        receipt=json.loads(path.with_suffix('.json').read_text())
        p=path.parent/'detail.json'
        require(digest(p)==dict(receipt['inputs'])[p.name],label+' listing changed')
        d=json.loads(p.read_text())['body']['queryEpisode'][0]
        require(d['EpisodeID']==receipt['id'] and d['channel']['descriptor']==r['channel'],label+' identity')
        require(d['started_at'][:19]==r['local_start'] and d['duration']==receipt['length'],label+' timing')
        labels.setdefault(p,[]).append(label)
        detail[label]=d
    require(len(labels)==13,'Missing programme')
    require(detail['Paper']['program']['ProgramID']==detail['Phone']['program']['ProgramID'],'Different series')
    require(detail['Paper']['next_episode']['EpisodeID']==detail['Phone']['EpisodeID'],'Not next episode')
    require(detail['Paper']['program']['title']==detail['Phone']['program']['title']=='همشاگردی سلام','Title changed')
    who=detail['Rebroadcast']['title'].split('سردار')[-1].split('-')[0].strip()
    p=folder.parent/data['police12']['file']
    require(digest(p)==data['police12']['sha256'],'Press account changed')
    tree=html.fromstring(p.read_text())
    for node in tree.xpath('//script|//style|//noscript|//svg'):node.drop_tree()
    lines=[' '.join(t.split()) for t in tree.xpath('//text()') if t.strip()]
    require(len(who.split())==2 and who in lines[147] and 'فرمانده کل فراجا' in lines[147],'Interview attribution')
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['labels','channel','listed_start','duration_s','series_title','metadata_sha256'])
    for p,names in labels.items():
        d=detail[names[0]]
        out.writerow([' '.join(names),d['channel']['descriptor'],d['started_at'][:19],d['duration'],d['program']['title'].strip(),digest(p)])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controlled_folder',type=Path)
    run(parser.parse_args().controlled_folder.resolve())

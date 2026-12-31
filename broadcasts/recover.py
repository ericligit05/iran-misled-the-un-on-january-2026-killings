"""Verify original HLS segments and regenerate a selected broadcast copy."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlparse
import urllib.request

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def check(path, expected):
    if digest(path)!=expected:
        raise ValueError(f'SHA-256 mismatch for {path.name}')


def get(url):
    u=urlparse(url)
    if u.scheme!='https' or not (u.hostname or '').endswith('.telewebion.ir'):
        raise ValueError('Unexpected media host')
    headers={'User-Agent':'Mozilla/5.0','Referer':'https://telewebion.ir/'}
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as r:
        return r.read()


def playlist(row):
    master=get(row['hls']).decode()
    wanted='_'+row['height']+'p.mp4/'
    url,=[l for l in master.splitlines() if l.startswith('https://') and wanted in l]
    data=get(url).decode()
    pairs=re.findall(r'^#EXTINF:([\d.]+),.*\n(https://[^\s]+)',data,re.M)
    if '#EXT-X-MEDIA-SEQUENCE:1\n' not in data.replace('\r','') or not pairs:
        raise ValueError('Playlist structure changed')
    result={}
    start=0
    for n,(duration,url) in enumerate(pairs,1):
        end=start+round(float(duration)*1000)
        result[n]=(start,end,url)
        start=end
    return result


def recover(row,directory,fetch):
    episode=row['episode']
    a,b=round(float(row['base_s'])*1000),round(float(row['end_s'])*1000)
    parts=[p for p in rows('segments.csv') if p['episode']==episode
           and int(p['start_ms'])>=a and int(p['end_ms'])<=b]
    current=playlist(row) if fetch else {}
    target=directory/episode
    if fetch:
        target.mkdir(parents=True,exist_ok=True)
    files=[]
    for part in parts:
        n=int(part['sequence'])
        if int(part['start_ms'])!=a:
            raise ValueError('Gap in the manifest')
        x=target/f'{n}.ts'
        if fetch and not x.exists():
            start,end,url=current[n]
            if (start,end)!=(a,int(part['end_ms'])):
                raise ValueError('Changed source interval')
            blob=get(url)
            if hashlib.sha256(blob).hexdigest()!=part['sha256']:
                raise ValueError(f'Source has changed for {episode} segment {n}')
            with x.open('xb') as f:
                f.write(blob)
        check(x,part['sha256'])
        files.append(x)
        a=int(part['end_ms'])
    if a!=b:
        raise ValueError('Incomplete interval')
    return files


def remux(files, output):
    command=['ffmpeg','-v','fatal','-n','-f','mpegts','-i','pipe:0','-map','0:v',
             '-map','0:a','-c','copy','-bsf:a','aac_adtstoasc',str(output)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as process:
        for path in files:
            process.stdin.write(path.read_bytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError('ffmpeg remux failed')


def frame(parent, seek, output):
    subprocess.run(['ffmpeg','-loglevel','error','-n','-threads','2','-ss',seek,'-i',
                    str(parent),'-frames:v','1','-update','1',str(output)],check=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('media',type=Path,help='Directory holding one segment folder per episode')
    p.add_argument('episode',help='Episode ID or all')
    p.add_argument('--fetch',action='store_true',help='Retrieve missing segments from Telewebion')
    p.add_argument('--output',type=Path,help='Write new MP4 copies here')
    p.add_argument('--frames',action='store_true',help='Check decoded PNGs against frame hashes')
    a=p.parse_args()
    copies=[r for r in rows('captures.csv') if a.episode in ('all', r['episode'])]
    if not copies:
        p.error('Unknown episode')
    if a.output:
        a.output.mkdir(parents=True,exist_ok=True)
    for r in copies:
        parts=recover(r,a.media,a.fetch)
        if a.output:
            path=a.output/r['filename']
            remux(parts,path)
            if digest(path)!=r['mp4_sha256']:
                print('Container differs after remux. Segment checks passed.',path.name)
        else:
            path=a.media/r['filename']
        if a.frames:
            with tempfile.TemporaryDirectory(dir=path.parent) as folder:
                for capture in rows('frames.csv'):
                    if capture['parent']==path.name:
                        tmp=Path(folder)/'frame.png'
                        frame(path,capture['seek_s'],tmp)
                        check(tmp,capture['sha256'])
        print('Verified source segments',path.name,len(parts))

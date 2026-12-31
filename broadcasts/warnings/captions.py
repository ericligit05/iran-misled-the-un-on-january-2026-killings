"""Extract caption strips on Channel Three, from a verified stream and two archival excerpts."""
import csv,hashlib,subprocess,argparse
from pathlib import Path

def strip(path,sha,start,output,legacy=False):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError('Source hash mismatch')
    rect='crop=iw:ih*.072:0:ih*.884,scale=995:-2' if legacy else 'crop=iw:ih*.069:0:ih*.883,scale=924:-2'
    subprocess.run(['ffmpeg','-v','fatal','-threads','1','-ss',str(start),'-i',str(path),'-an',
                    '-vf',rect,'-frames:v','1','-update','1','-y',str(output)],check=True)
    if not output.exists():raise ValueError('No image '+str(output))

def run(root,out):
    out.mkdir(exist_ok=True,parents=True)
    early={int(r['sequence']):r for r in csv.DictReader((root/'early/index.csv').open())}
    sources={r['label']:r for r in csv.DictReader((root/'sources.csv').open())}
    for n in [102,103,104,105]:
        r=early[n]
        strip(root.parent/r['file'],r['sha256'],4,out/f'early-{n}.png')
    for key,ss in [('Approach',[73,77,84]),('Guest',[177,181,189])]:
        r=sources[key]
        for s in ss:
            strip(root.parent/r['file'],r['sha256'],s,out/f'{key}-{s}.png',True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controlled_root',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    run(args.controlled_root,args.output)

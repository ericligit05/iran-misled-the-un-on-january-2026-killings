"""Match a minute of each Channel One report to other recordings. No playback."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parent
RATE = 4000
STEP = 4
COUNT = 15
REFERENCES = {'0x16b63920':148,'0x16b63cb3':144}


def samples(path):
    cmd = ['ffmpeg','-v','error','-i',str(path),'-vn','-map','0:a:0',
           '-ac','1','-ar',str(RATE),'-f','s16le','pipe:1']
    data = subprocess.check_output(cmd)
    return np.frombuffer(data,dtype='<i2').astype(float)


def compare(source, start, target):
    """Independent best normalized correlation over the target for each source block."""
    n = STEP*RATE
    target = target-target.mean()
    c = np.cumsum(np.r_[0.,target*target])
    norm = np.sqrt(np.maximum(c[n:]-c[:-n],1.e-7))
    size = 1 << (len(target)+n).bit_length()
    spectrum = np.fft.rfft(target,size)
    for j in range(COUNT):
        s = start+j*STEP
        x = source[s*RATE:s*RATE+n]
        if len(x) != n:
            raise ValueError('Short reference')
        x = x-x.mean()
        cross = np.fft.irfft(spectrum*np.fft.rfft(x[::-1],size),size)[n-1:len(target)]
        score = cross/norm/max(1.,np.sqrt(x.dot(x)))
        t = score.argmax()
        yield s,t/RATE,float(score[t])


def run(media, out, require_hash=True):
    with (ROOT/'captures.csv').open(encoding='utf8',newline='') as f:
        rows = {r['episode']:r for r in csv.DictReader(f) if r['kind']=='national'}
    sound = {}
    for e,r in rows.items():
        p = media/r['filename']
        if require_hash and hashlib.sha256(p.read_bytes()).hexdigest()!=r['mp4_sha256']:
            raise ValueError(f'Different input for {e}')
        sound[e] = samples(p)
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(['ref','candidate','ref_start_s','candidate_start_s','peak','offset_s'])
    for ref,start in REFERENCES.items():
        for e,row in rows.items():
            if e==ref:
                continue
            for s,t,value in compare(sound[ref],start,sound[e]):
                a = s+float(rows[ref]['base_s'])
                b = t+float(row['base_s'])
                writer.writerow([ref,e,int(a),f'{b:.5f}',f'{value:.4f}',f'{b-a:.5f}'])


if __name__ == '__main__':
    import sys
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--remux',action='store_true',help='Accept separately verified segment copies in new containers')
    a=p.parse_args()
    run(a.directory,sys.stdout,not a.remux)

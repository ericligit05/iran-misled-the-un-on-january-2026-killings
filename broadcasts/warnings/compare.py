"""Compare selected recordings with the retained audio, without playback."""
import argparse, csv, hashlib, subprocess, sys
from pathlib import Path

RATE = 4000
HERE = Path(__file__).resolve().parent

def decode(path):
    import numpy as np
    cmd = ['ffmpeg','-v','fatal','-threads','1','-i',str(path),'-map','0:a:0',
           '-vn','-ac','1','-ar',str(RATE),'-f','s16le','-']
    return np.frombuffer(subprocess.check_output(cmd),dtype='<i2').astype('float64')


def compare(source, target, seconds):
    """Report the highest normalized correlation anywhere in the target for each block."""
    import numpy as np
    n = int(RATE*seconds)
    k = 1 << (n+len(target)).bit_length()
    spectrum = np.fft.rfft(target,k)
    def window_sum(x):
        z=np.cumsum(np.r_[0.,x])
        return z[n:]-z[:-n]
    norm = np.sqrt(np.maximum(window_sum(target*target)-window_sum(target)**2/n,1e-7))
    for i in range(0,len(source)-n+1,n):
        x=source[i:i+n]
        x=x-x.mean()
        corr=np.fft.irfft(spectrum*np.fft.rfft(x[::-1],k),k)[n-1:len(target)]
        corr=corr/norm/max(np.linalg.norm(x),.1)
        j=int(corr.argmax())
        yield i/RATE,j/RATE,float(corr[j])


def run(index,dezful=False):
    with index.open() as f:
        rows={r['label']:r for r in csv.DictReader(f)}
    manifest=HERE/('dezful-sources.csv' if dezful else 'sources.csv')
    with manifest.open() as f:
        expect={r['label']:r.get('sha256',r.get('SHA256')) for r in csv.DictReader(f)}
    def get(name):
        r=rows[name]
        path=index.parent.parent/r['file']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expect[name]:
            raise ValueError('Hash mismatch for '+name)
        return decode(path),float(r['base_s'])
    out=csv.writer(sys.stdout,lineterminator='\n')
    if dezful:
        out.writerow(['source','target','source_s','length_s','target_s','peak'])
        x,_=get('Mehr')
        for dst in ['Earlier','National','Regional','Morning']:
            y,t=get(dst)
            for i,j,c in compare(x,y,1):
                out.writerow(['Mehr',dst,i,1,f'{t+j:.5f}',f'{c:.5f}'])
        return
    out.writerow(['source','target','length_s','source_s','target_s','peak'])
    for src,dst in [('Previous','Paper'),('Chief','Rebroadcast'),('Report','Provincial'),('Phone','Repeat')]:
        x,s=get(src)
        y,t=get(dst)
        for i,j,c in compare(x,y,2):
            out.writerow([src,dst,2,f'{s+i:.5f}',f'{t+j:.5f}',f'{c:.5f}'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index',type=Path)
    parser.add_argument('--dezful',action='store_true')
    args=parser.parse_args()
    run(args.index.resolve(),args.dezful)

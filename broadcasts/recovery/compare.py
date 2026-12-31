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


def run(records):
    with (HERE/'sources.csv').open() as f:
        expected={r['label']:r['SHA256'] for r in csv.DictReader(f)}
    with records.open() as f:
        copies={r['label']:r for r in csv.DictReader(f)}
    def load(label):
        row=copies[label]
        p=records.parent.parent/row['file']
        if hashlib.sha256(p.read_bytes()).hexdigest()!=expected[label]:
            raise ValueError('Different input for '+label)
        return decode(p),float(row['base_s'])
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['source','target','source_s','length_s','target_s','peak'])
    for label,targets,step in [('Post',['IRINN','One','Tehran','Clip','Two'],2),
                               ('Mehr',['Earlier','National','Regional','Morning'],1)]:
        s,_=load(label)
        for name in targets:
            t,base=load(name)
            for i,j,c in compare(s,t,step):
                writer.writerow([label,name,i,step,f'{j+base:.5f}',f'{c:.5f}'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('recordings',type=Path,help='Controlled file index for the verification copies')
    run(p.parse_args().recordings.resolve())

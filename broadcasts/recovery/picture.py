"""Compare the centre of news frames without displaying or saving any image."""
import csv,sys,subprocess,hashlib,argparse
from pathlib import Path
import numpy as np

def sample(p, start, seconds):
    data = subprocess.check_output(['ffmpeg','-v','fatal','-threads','1','-ss',str(start),
                                   '-i',str(p),'-t',str(seconds),'-an','-vf',
                                   'fps=4,scale=96:54:flags=area,format=gray','-f','rawvideo','-'])
    frames=np.frombuffer(data,dtype='uint8').reshape(-1,54,96)[:,6:38,18:78]
    x=frames.astype('float32').reshape(len(frames),-1)
    x-=x.mean(1,keepdims=True)
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-6)

def main(records):
    with records.open() as f:
        rows={r['label']:r for r in csv.DictReader(f)}
    with (Path(__file__).parent/'sources.csv').open() as f:
        expected={r['label']:r['SHA256'] for r in csv.DictReader(f)}
    def read(label,start,end):
        row=rows[label]
        p=records.parent.parent/row['file']
        if hashlib.sha256(p.read_bytes()).hexdigest()!=expected[label]:
            raise ValueError('Different file for '+label)
        return sample(p,start-float(row['base_s']),end-start)
    ref=read('IRINN',1585,1670)
    test=read('Two',1636,1674)
    c=test@ref.T
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['channel_two_s','irinn_s','peak','median_across_target'])
    for i,row in enumerate(c):
        j=int(row.argmax())
        w.writerow([1636+i/4,1585+j/4,f'{row[j]:.5f}',f'{np.median(row):.5f}'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('recordings',type=Path)
    main(p.parse_args().recordings.resolve())

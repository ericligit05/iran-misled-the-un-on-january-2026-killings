"""Check visual reuse of the Channel Two narration, without saving the underlying pictures."""
from pathlib import Path
import argparse,csv,hashlib,subprocess,sys
import numpy as np

def load(root,label,rows,sources):
    r=rows[label]
    path=root.parent.parent/r['file']
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sources[label]['sha256']:
        raise ValueError('Different verification excerpt '+label)
    cmd=['ffmpeg','-v','error','-threads','1','-i',str(path),'-an','-vf','fps=10:start_time=0,crop=iw*.60:ih*.50:iw*.20:ih*.23,scale=48:30,format=gray','-threads','1','-f','rawvideo','-']
    x=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(-1,48*30).astype('float32')
    x=x-x.mean(axis=1,keepdims=True)
    return x/np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True)),float(r['base_s'])

def run(index,public):
    rows={r['label']:r for r in csv.DictReader(index.open())}
    sources={r['label']:r for r in csv.DictReader((public/'sources.csv').open())}
    a,s=load(index,'Report',rows,sources)
    b,t=load(index,'Provincial',rows,sources)
    c,u=load(index,'State',rows,sources)
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['source_s','best_s','best_correlation','near_s','near_correlation','control_s','control_correlation'])
    for k in range(1458,1574):
        x=a[round((k-s)*10)]
        z=b@x
        w=c@x
        h=int(z.argmax())
        ctrl=int(w.argmax())
        # Use the displacement estimated independently from sound in the two intervals.
        pos=round((k-(496.245 if k<1552 else 495.644)-t)*10)
        hit=pos-3+int(z[pos-3:pos+4].argmax())
        out.writerow([k,f'{t+h/10:.1f}',f'{z[h]:.5f}',f'{t+hit/10:.1f}',f'{z[hit]:.5f}',f'{u+ctrl/10:.1f}',f'{w[ctrl]:.5f}'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('index',type=Path)
    args=p.parse_args()
    run(args.index.resolve(),Path(__file__).parent)

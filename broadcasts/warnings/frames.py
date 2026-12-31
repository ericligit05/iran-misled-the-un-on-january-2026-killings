"""Extract only the visible hands, live indicators and warning labels from verified video records."""
from pathlib import Path
import csv, subprocess, hashlib, argparse

# Source labels, archive seconds, fractional rectangles x y width height.
STILLS=[
    ('Paper',7545,.073,.896,.86,.061,'turnout'),
    ('One',802,.83,.883,.17,.07,'one-start'),
    ('One',980,.83,.883,.17,.07,'one-end'),
    ('Supreme',1892,.83,.883,.17,.07,'supreme-start'),
    ('Supreme',2024,.83,.883,.17,.07,'supreme-end'),
    ('State',124,.83,.883,.17,.07,'state'),
    ('Chief',820,.83,.883,.17,.07,'chief'),
    ('Police',2546,0,.833,1,.14,'both'),
    ('Police',2560,0,.833,1,.14,'both-again'),
    ('Paper',7479,.16,.53,.68,.39,'paper'),
    ('Paper',7479,.76,0,.24,.26,'live'),
    ('Phone',467,.16,.53,.68,.25,'first-phone'),
    ('Repeat',2639,.16,.53,.68,.25,'second-phone'),
    ('Phone',467,.76,0,.24,.26,'first-live'),
    ('Repeat',2639,.76,0,.24,.26,'second-live'),
    ('Phone',467,.090,.881,.83,.054,'first-strip'),
    ('Repeat',2639,.090,.881,.83,.054,'second-strip'),
    ('Banner',20,0,.82,1,.063,'provincial-strip'),
]
for sec in [3,11,16,46]:
    STILLS.append(('RegionalAdvice',1290+sec,0,.865,1,.108,'region-'+str(sec)))
for sec in [110,113,116,119,122,126,129,132,136,139,142]:
    STILLS.append(('Guards',920+sec,0,.879,1,.065,'notice-'+str(sec)))
for sec in [40,46,54,61,66]:
    STILLS.append(('PoliceReading',1100+sec,0,.879,1,.065,'later-'+str(sec)))
for sec in [1,10,111,115,118,121,124]:
    STILLS.append(('State',sec,0,.879,1,.065,'guard-'+str(sec)))
for sec in [49,52,56,60,63,67,70,74,77]:
    STILLS.append(('Police',2490+sec,0,.91,1,.063,'police-'+str(sec)))
def run(index,output):
    output.mkdir(exist_ok=True,parents=True)
    with index.open() as f:
        records={r['label']:r for r in csv.DictReader(f)}
    for tag,sec,x,y,w,h,name in STILLS:
        r=records[tag]
        p=index.parent.parent/r['file']
        if hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError(tag+' hash mismatch')
        local=sec-float(r['base_s'])
        subprocess.run(['ffmpeg','-v','fatal','-threads','1','-ss',str(local),'-i',str(p),'-an',
                        '-vf',f'crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},scale=iw*sar:ih',
                        '-frames:v','1','-y','-update','1',str(output/(name+'.png'))],check=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index',type=Path)
    parser.add_argument('output_folder',type=Path)
    args=parser.parse_args()
    run(args.index.resolve(),args.output_folder)

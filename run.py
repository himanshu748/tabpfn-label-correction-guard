"""Stress test validation claims against a bounded number of label corrections."""
import argparse,csv,math
from pathlib import Path

def tolerates(r,s,cap):
    n=int(r['test_rows'])
    if r['accuracy']:
        gain=round(n*(float(s['accuracy'])-float(r['accuracy'])))
        return gain,2
    # Both prediction and target must lie in [0, cap]. Bound loss after corrections.
    gain=n*(float(r['rmse'])**2-float(s['rmse'])**2)
    return gain,2*cap**2

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--changes',type=int,default=2)
    parser.add_argument('--cap',type=float,default=5.01)
    parser.add_argument('--file',default=Path(__file__).with_name('bench.csv'))
    a=parser.parse_args()
    if a.changes<0 or a.cap<=0: parser.error('invalid assumptions')
    rows=list(csv.DictReader(open(a.file)))
    for b in rows:
        if b['mode']!='off':continue
        for t in rows:
            if t['mode']=='off' or any(b[k]!=t[k] for k in ('dataset','seed','test_rows','train_rows')):continue
            g,damage=tolerates(b,t,a.cap)
            print(t['dataset'],t['mode'],'gain',round(g,5),'worst-case floor',round(g-a.changes*damage,5),
                  'certified corrections',max(-1,math.ceil(g/damage)-1),
                  'PASS' if g>a.changes*damage else 'REVIEW')

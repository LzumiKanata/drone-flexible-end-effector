from pathlib import Path
import sys,json,csv
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT));from study import simulate
s=json.loads((ROOT/'results/summary.json').read_text());r=list(csv.DictReader(open(ROOT/'results/holdout_results.csv')));out=[]
for g in ['R','S','H0','P']:
 rr=[x for x in r if x['group']==g];rr=sorted(rr,key=lambda x:float(x['peak']));cases=[rr[0],rr[len(rr)//2],rr[-1]]
 for x in cases:
  m=simulate(float(x['k']),float(x['c']),float(x['preload']),mass=float(x['mass']),tip=float(x['tip_mass']),kc=float(x['kc']),cc=float(x['cc']),v=float(x['speed']),d=float(x['overtravel']),method='Radau',rtol=2e-9,step=.0002)
  err=abs(m['peak']-float(x['peak']))/m['peak'];out.append(dict(group=g,id=x['id'],peak_relative_error=err,steady_relative_error=abs(m['steady']-float(x['steady']))/m['steady']))
assert max(x['peak_relative_error'] for x in out)<1e-4,out
(ROOT/'results/independent_solver_checks.json').write_text(json.dumps(out,indent=2));print('12 holdout solver checks passed; max peak error',max(x['peak_relative_error'] for x in out))

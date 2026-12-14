"""Frozen QF design, paired dry-friction sensitivity, no design reselection."""
from pathlib import Path
import sys,csv,json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from friction_model import simulate
D=R.parent/'research_v3/results'
q=json.loads((D/'plateau_design.json').read_text())
cases=json.loads((D/'plateau_scenarios.json').read_text())
rows=[]
for force in [0.,.05,.1,.2]:
 for case in cases:
  env={k:v for k,v in case.items() if k!='id'}
  m=simulate({**q,'probe_dry_friction':force},env)
  rows.append(dict(friction_N=force,id=case['id'],**m))
 with (R/'results/probe_friction.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 group=[r for r in rows if r['friction_N']==force]
 print(force,sum(r['success'] for r in group),min(r['probe_steady'] for r in group),max(r['probe_steady'] for r in group),max(r['probe_peak'] for r in group),flush=True)
summary=[]
for force in [0.,.05,.1,.2]:
 g=[r for r in rows if r['friction_N']==force]
 summary.append(dict(friction_N=force,n=len(g),success=sum(r['success'] for r in g),probe_min=min(r['probe_steady'] for r in g),probe_max=max(r['probe_steady'] for r in g),peak_max=max(r['probe_peak'] for r in g)))
(R/'results/probe_friction_summary.json').write_text(json.dumps(summary,indent=2))

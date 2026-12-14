from pathlib import Path
import sys,csv,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
from friction_model import simulate
D=R.parent/'research_v3/results'
q=json.loads((D/'plateau_design.json').read_text());cases=json.loads((D/'plateau_scenarios.json').read_text())
summary=json.loads((R/'results/probe_friction_summary.json').read_text())
rows=list(csv.DictReader((R/'results/probe_friction.csv').open()))
for force in [.3,.4]:
 group=[]
 for case in cases:
  env={k:v for k,v in case.items() if k!='id'}
  m=simulate({**q,'probe_dry_friction':force},env)
  item=dict(friction_N=force,id=case['id'],**m);group.append(item);rows.append(item)
 summary.append(dict(friction_N=force,n=len(group),success=sum(r['success'] for r in group),probe_min=min(r['probe_steady'] for r in group),probe_max=max(r['probe_steady'] for r in group),peak_max=max(r['probe_peak'] for r in group)))
 print(summary[-1],flush=True)
 with (R/'results/probe_friction.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(R/'results/probe_friction_summary.json').write_text(json.dumps(summary,indent=2))
# Independently check the lowest-stable-force case with a stiff solver.
group=[r for r in rows if float(r['friction_N'])==.4]
worst=min(group,key=lambda r:float(r['probe_steady']));env={k:v for k,v in cases[int(worst['id'])].items() if k!='id'}
ref=simulate({**q,'probe_dry_friction':.4},env,method='Radau',rtol=2e-9,step=.0002)
(R/'results/friction_solver_check.json').write_text(json.dumps(dict(id=worst['id'],peak_relative_difference=abs(ref['probe_peak']-float(worst['probe_peak']))/ref['probe_peak'],steady_absolute_difference=abs(ref['probe_steady']-float(worst['probe_steady']))),indent=2))

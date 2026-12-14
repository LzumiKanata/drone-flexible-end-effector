"""Frozen, new-seed virtual force-law comparison using the V4 CAD local kinetic metric.
This isolates target law behaviour under a common reference inertia; not the performance of the enlarged B cartridge.
"""
from pathlib import Path
import sys,json,csv,time
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));import cad_local_model as mod
import numpy as np
O=R/'validation';O.mkdir(exist_ok=True);mod.A['probe_stroke']=.004
Q=json.loads((R.parent/'research_v3/results/designs.json').read_text())['Q'];F={**Q,'probe_law':'plateau','plateau_force':.98,'gap':.0012};B={**Q,'probe_law':'preloaded','probe_preload':.956,'kq':20.,'gap':.0012}
configs=[('linear_gap2p522_f0p1',Q,.1),('linear_gap1p2_f0p1',{**Q,'gap':.0012},.1),('plateau_gap1p2_f0p1',F,.1),('preloaded_gap1p2_f0p1',B,.1),('plateau_gap1p2_f0p2',F,.2),('preloaded_gap1p2_f0p2',B,.2)]
(O/'designs.json').write_text(json.dumps({name:{**d,'probe_dry_friction':fd} for name,d,fd in configs},indent=2))
rng=np.random.default_rng(20261209);cases=[]
for i in range(96):
 cases.append(dict(id=i,mass=float(rng.uniform(.6,1)),tip_mass=float(mod.CAD_MASS*rng.uniform(.9,1.1)),v=float(rng.uniform(.04,.2)),d=float(rng.uniform(.003,.007)),angle_deg=float(rng.uniform(0,12)),azimuth=float(rng.uniform(0,2*np.pi)),error=float(rng.uniform(0,.003)),pad_factor=float(rng.uniform(.8,1.2)),k_factor=float(rng.uniform(.9,1.1)),pre_factor=float(rng.uniform(.95,1.05)),probe_factor=float(rng.uniform(.9,1.1)),gap_error=float(rng.uniform(-.0005,.0005)),mu_foot=float(rng.uniform(.35,.55)),mu_probe=float(rng.uniform(.1,.2)),roughness=rng.uniform(-.00008,.00008,3).tolist()))
(O/'scenarios.json').write_text(json.dumps(cases,indent=2));records=[];start=time.time()
for case in cases:
 env={k:v for k,v in case.items() if k!='id'}
 for name,d,fd in configs:
  m=mod.simulate({**d,'probe_dry_friction':fd},env)
  # Simulate checks stroke using the same four-mm limit as the stop.
  m['success']=bool(m['success'] and m['max_probe_retraction_mm']<=4.)
  records.append(dict(id=case['id'],configuration=name,**m))
 with (O/'results.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
 if case['id']%8==0:print('case',case['id'],'runs',len(records),'elapsed_s',round(time.time()-start),flush=True)
summary={}
for name,_,_ in configs:
 rr=[r for r in records if r['configuration']==name]
 summary[name]=dict(n=len(rr),success=sum(r['success'] for r in rr),probe_min=min(r['probe_steady'] for r in rr),probe_max=max(r['probe_steady'] for r in rr),probe_peak_max=max(r['probe_peak'] for r in rr),total_peak_max=max(r['total_peak'] for r in rr),stroke_max_mm=max(r['max_probe_retraction_mm'] for r in rr))
(O/'summary.json').write_text(json.dumps(dict(seed=20261209,summary=summary,elapsed_s=time.time()-start,limitations=['Common local V4 CAD inertia, not the enlarged B cartridge inertia or an integrated B assembly','Small-angle contact model and a constant nominal inertia matrix; not a finite-angle multibody proof','No experiment or flight data; no unconditional reliability interpretation','Scenarios sampled from specified uniform ranges, not field probabilities','4mm common mechanical stop; mass is a correlated 0.9-1.1 geometric-density scale']),indent=2));print(json.dumps(summary,indent=2))

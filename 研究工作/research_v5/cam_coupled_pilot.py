"""Controlled cam rotational-inertia ablation on a common local reference system.
Only cam-axis kinetic coupling varies; no full integrated B/C performance claim.
"""
from pathlib import Path
import sys,json,csv,time
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
s=(R/'cad_local_model.py').read_text();old="  q,v=y[:7],y[7:];Q,*_=forces(t,q,v);return np.r_[v,invmass@Q]"
new='''  q,v=y[:7],y[7:];Q,*_=forces(t,q,v)
  jc=design.get('cam_inertia',0.)
  if not jc:return np.r_[v,invmass@Q]
  re=q[1]+gap-q[6];rv=v[1]-v[6]
  force_nom=.956+20*re;ktheta=.003
  theta2=.6**2+2*(.956*re+10*re*re)/ktheta
  if theta2<=0:raise ValueError('Outside cam energy relation domain')
  theta=np.sqrt(theta2);dphi=force_nom/(ktheta*theta);ddphi=20/(ktheta*theta)-force_nom*dphi/(ktheta*theta**2)
  b=np.array([0.,dphi,0.,0.,-1.,0.,-dphi])
  convective=jc*b*ddphi*rv**2
  arhs=invmass@(Q-convective);invb=invmass@b
  acc=arhs-jc*invb*(b@arhs)/(1+jc*(b@invb))
  return np.r_[v,acc]'''
assert old in s;s=s.replace(old,new);(R/'cam_coupled_model.py').write_text(s)
import cam_coupled_model as mod
mod.A['probe_stroke']=.004
Jb=json.loads((R/'reflected_inertia_summary.json').read_text())['cam_axis_inertia_kg_m2'];Jc=json.loads((R/'reflected_inertia_summary_c.json').read_text())['cam_axis_inertia_kg_m2']
Q=json.loads((R.parent/'research_v3/results/designs.json').read_text())['Q'];d={**Q,'probe_law':'preloaded','probe_preload':.956,'kq':20.,'gap':.0012,'probe_dry_friction':.1}
cases=json.loads((R/'validation/scenarios.json').read_text());rows=[];start=time.time()
for case in cases[::8]:
 env={k:v for k,v in case.items() if k!='id'}
 for name,jc in [('no_cam_inertia',0.),('roller_R1p5',Jb),('roller_R2p5',Jc)]:
  value=mod.simulate({**d,'cam_inertia':jc},env)
  rows.append(dict(id=case['id'],configuration=name,**value));print(case['id'],name,value['success'],round(value['probe_peak'],4),flush=True)
 with (R/'cam_inertia_pilot.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
checks=[]
for name,jc in [('roller_R1p5',Jb),('roller_R2p5',Jc)]:
 worst=max([r for r in rows if r['configuration']==name],key=lambda r:r['probe_peak']);env={k:v for k,v in cases[worst['id']].items() if k!='id'}
 ref=mod.simulate({**d,'cam_inertia':jc},env,method='Radau',rtol=2e-9,step=.0002);diff=abs(ref['probe_peak']-worst['probe_peak'])/ref['probe_peak'];assert diff<1e-4;checks.append(dict(configuration=name,id=worst['id'],peak_relative_difference=diff))
# Power identity for the additional cam term, checked by independent finite differences.
rng=np.random.default_rng(20261210);errs=[]
def kinetic(q,v,J):
 re=q[1]-q[6];th=np.sqrt(.6**2+2*(.956*re+10*re*re)/.003);phip=(.956+20*re)/(.003*th);return .5*J*(phip*(v[1]-v[6])-v[4])**2
for _ in range(100):
 q=np.zeros(7);q[1]=rng.uniform(0,.004);v=rng.normal(size=7)*.1;a=rng.normal(size=7);dt=1e-7;re=q[1]-q[6];th=np.sqrt(.36+2*(.956*re+10*re*re)/.003);phip=(.956+20*re)/(.003*th);phipp=20/(.003*th)-(.956+20*re)*phip/(.003*th**2);b=np.array([0,phip,0,0,-1,0,-phip]);rv=v[1]-v[6]
 torque_power=v@(Jb*b*(b@a+phipp*rv**2));finite=(kinetic(q+v*dt+.5*a*dt**2,v+a*dt,Jb)-kinetic(q-v*dt+.5*a*dt**2,v-a*dt,Jb))/(2*dt)
 errs.append(abs(torque_power-finite)/max(abs(torque_power),abs(finite),1e-12))
assert max(errs)<1e-5
summary={}
for name in ['no_cam_inertia','roller_R1p5','roller_R2p5']:
 rr=[r for r in rows if r['configuration']==name];summary[name]=dict(n=len(rr),success=sum(r['success'] for r in rr),probe_peak_max=max(r['probe_peak'] for r in rr),total_peak_max=max(r['total_peak'] for r in rr),probe_min=min(r['probe_steady'] for r in rr),probe_max=max(r['probe_steady'] for r in rr))
(R/'cam_inertia_pilot_summary.json').write_text(json.dumps(dict(summary=summary,solver_checks=checks,cam_kinetic_power_max_relative_difference=max(errs),elapsed_s=time.time()-start,limitations=['36 exploratory comparisons on 12 previously generated cases, not an independent full-system validation','Common reference inertia plus only cam-axis rotational kinetic coupling; enlarged B/C assembly mass/support geometry not integrated','Small-angle support and friction model; bearing-loss law held fixed to isolate inertia']),indent=2));print(json.dumps(summary,indent=2))

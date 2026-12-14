"""Prospective additional study; does not re-select the frozen Q design."""
from pathlib import Path
import json,csv,itertools,sys
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from coupled import *
from scipy.integrate import cumulative_trapezoid
O=R/'results'
def write(name,rows):
 keys=list(dict.fromkeys(k for x in rows for k in x))
 with (O/(name+'.csv')).open('w') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def run():
 designs=json.loads((O/'designs.json').read_text());Q=designs['Q'];flat={**Q,'probe_law':'plateau','plateau_force':.98,'gap':.0012}
 (O/'plateau_design.json').write_text(json.dumps(flat,indent=2))
 boundary=[]
 for i,(kf,pf,d) in enumerate(itertools.product([.9,1.1],[.95,1.05],[.003,.007])):
  env=dict(k_factor=kf,pre_factor=pf,d=d,v=.2,angle_deg=12.,error=.003,mu_foot=.35,mu_probe=.1,probe_factor=1.1,gap_error=.0001,pad_factor=.8,roughness=[.00008]*3)
  for g,des in {**designs,'QF':flat}.items():boundary.append(dict(id=i,group=g,**simulate(des,env)))
 write('boundary_cases',boundary)
 # New held-out paired scenarios with expanded mounting offset tolerance.
 rng=np.random.default_rng(20261207);cases=[];rows=[]
 for i in range(96):
  env=dict(mass=float(rng.uniform(.6,1)),tip_mass=float(rng.uniform(.05,.15)),v=float(rng.uniform(.04,.2)),d=float(rng.uniform(.003,.007)),angle_deg=float(rng.uniform(0,12)),azimuth=float(rng.uniform(0,2*np.pi)),error=float(rng.uniform(0,.003)),pad_factor=float(rng.uniform(.8,1.2)),k_factor=float(rng.uniform(.9,1.1)),pre_factor=float(rng.uniform(.95,1.05)),probe_factor=float(rng.uniform(.9,1.1)),gap_error=float(rng.uniform(-.0005,.0005)),mu_foot=float(rng.uniform(.35,.55)),mu_probe=float(rng.uniform(.1,.2)),roughness=rng.uniform(-.00008,.00008,3).tolist())
  cases.append(dict(id=i,**env))
  for g,des in [('Q',Q),('QF',flat)]:rows.append(dict(id=i,group=g,**simulate(des,env)))
  if i%16==0:print('plateau holdout',i,flush=True)
 write('plateau_holdout',rows);(O/'plateau_scenarios.json').write_text(json.dumps(cases,indent=2))
 m,tr=simulate(flat,trace=True);np.savez_compressed(O/'trace_QF.npz',**tr)
 # Synthesize the working cam pitch curve by energy balance, not claim a new cam principle.
 x=np.linspace(0,.004,801);force=.98*np.tanh(x/.00025)+20*x
 U=.98*.00025*(np.logaddexp(x/.00025,-x/.00025)-np.log(2))+.5*20*x*x
 ktheta=.004;theta0=.5;theta=np.sqrt(theta0**2+2*U/ktheta);phi=theta-theta0;base_radius=.008;rho=base_radius+x
 dxdt=np.divide(ktheta*theta,force,out=np.zeros_like(x),where=force>1e-5)
 pressure=np.rad2deg(np.arctan(dxdt/rho));working=x>=.0005
 # Near-zero transition is excluded from the cam working segment; it is a separate entry ramp.
 cam=[dict(retraction_mm=float(a*1000),force_N=float(b),energy_J=float(c),angle_rad=float(d),pitch_x_mm=float(r*np.cos(p)*1000),pitch_y_mm=float(r*np.sin(p)*1000),pressure_angle_deg=float(pa),working=bool(w)) for a,b,c,d,r,p,pa,w in zip(x,force,U,theta,rho,phi,pressure,working)]
 write('cam_pitch_curve',cam)
 checks=[]
 for i in [0,32,64]:
  env={k:v for k,v in cases[i].items() if k!='id'};ref=simulate(flat,env,method='Radau',rtol=2e-9,step=.0002);val=next(r for r in rows if r['id']==i and r['group']=='QF')
  checks.append(abs(ref['total_peak']-val['total_peak'])/ref['total_peak'])
 summary=dict(nominal=m,cam_max_working_pressure_angle_deg=float(pressure[working].max()),cam_working_angle_span_deg=float((theta[-1]-theta[working][0])*180/np.pi),cam_energy_identity_rel_error=float(np.max(np.abs((.5*ktheta*(theta**2-theta0**2)-U)))/max(U)),solver_max_peak_relative_error=max(checks),holdout={},boundary={})
 for g in ['Q','QF']:
  rr=[x for x in rows if x['group']==g];summary['holdout'][g]=dict(n=len(rr),success=sum(x['success'] for x in rr),probe_min=min(x['probe_steady'] for x in rr),probe_max=max(x['probe_steady'] for x in rr),probe_peak_max=max(x['probe_peak'] for x in rr),total_peak_max=max(x['total_peak'] for x in rr))
 for g in list(designs)+['QF']:
  rr=[x for x in boundary if x['group']==g];summary['boundary'][g]=dict(n=len(rr),success=sum(x['success'] for x in rr),friction_fail=sum(x['static_friction_margin']<0 for x in rr),probe_min=min(x['probe_steady'] for x in rr),probe_max=max(x['probe_steady'] for x in rr))
 (O/'nonlinear_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':run()

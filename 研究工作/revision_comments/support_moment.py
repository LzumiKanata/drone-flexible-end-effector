"""Conditional three-foot moment budget, with independent unilateral root checks."""
from pathlib import Path
import sys,json,csv,itertools
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
from scipy.optimize import root
Sg=json.loads((R.parent/'research_v5/gravity/summary.json').read_text());N=Sg['normal_force_lower_N'];Q=1.2;S=N-Q
a=.02;theta=.06;alpha=np.deg2rad(12);hh=.00008;phi=np.arange(3)*2*np.pi/3
pos=a*np.c_[np.cos(phi),np.sin(phi)];B=np.c_[np.ones(3),pos]
hf=.013;hq=.01552199860185707;mg=max(abs(Sg['nominal_generalized_gravity_positive_axis']['x'][4]),abs(Sg['nominal_generalized_gravity_positive_axis']['y'][5]))
friction_moment=.35*S*hf+.1*Q*hq;moment=friction_moment+mg
rows=[];witnesses=[];errs=[]
for ic,scales in enumerate(itertools.product([.8,1.2],repeat=3)):
 k=6000*np.array(scales);H=B.T@(k[:,None]*B)+np.diag([0,theta,theta]);Hi=np.linalg.inv(H)
 loadmap=(k[:,None]*B)@Hi;gh=loadmap@(B.T*k)-np.diag(k)
 fnmin=[]
 for i in range(3):
  l=loadmap[i];direction=l[1:]/np.linalg.norm(l[1:]);heights=-hh*np.sign(gh[i]);external=-moment*direction;al=-alpha*direction
  lb=l[0]*S-np.linalg.norm(l[1:])*(theta*alpha+moment)-hh*np.sum(abs(gh[i]));fnmin.append(lb)
  target=np.r_[S,theta*al+external];x=Hi@(target+B.T@(k*heights));ff=k*(B@x-heights)
  assert abs(ff[i]-lb)<1e-10;assert min(ff)>0
  def residual(q):
   f=k*np.maximum(0,B@q-heights)
   return np.r_[sum(f)-S,pos.T@f+theta*q[1:]-target[1:]]
  z=root(residual,x+[1e-5,1e-4,-1e-4],tol=1e-10);err=float(np.max(abs(residual(z.x))));assert z.success and err<1e-8;errs.append(err)
  witnesses.append(dict(corner=ic,foot=i+1,load_lower_N=float(lb),root_residual=err))
 hs=Hi[1:]@(B.T*k)
 tilt_bound=np.linalg.norm(Hi[1:,0]*S)+np.linalg.norm(Hi[1:,1:],2)*(theta*alpha+moment)+hh*np.sum(np.linalg.norm(hs,axis=0))
 rows.append(dict(corner=ic,k1_N_m=k[0],k2_N_m=k[1],k3_N_m=k[2],foot1_lower_N=fnmin[0],foot2_lower_N=fnmin[1],foot3_lower_N=fnmin[2],tilt_norm_upper_deg=float(np.rad2deg(tilt_bound))))
with (R/'support_moment_corners.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
out=dict(total_normal_N=N,probe_N=Q,foot_normal_sum_N=S,foot_friction_moment_bound_Nm=friction_moment,nominal_gravity_moment_bound_Nm=mg,normal_foot_moment_inradius_Nm=S*a/2,normal_foot_moment_reserve_for_0p05_each_Nm=(S-.15)*a/2,stiffness_corners=8,worst_certified_foot_load_N=min(min(x['foot1_lower_N'],x['foot2_lower_N'],x['foot3_lower_N']) for x in rows),largest_tilt_bound_deg=max(x['tilt_norm_upper_deg'] for x in rows),root_checks=24,max_root_residual=max(errs),assumptions=dict(alpha_disk_deg=12,height_error_box_mm=.08,tilt_stiffness_Nm_rad=theta,probe_moment_arm_m=hq,foot_moment_arm_m=hf),limitations=['Local linear fixed-force model with Q=1.2 N; not coupled actual force-law/protrusion equilibrium','For each of eight explicitly evaluated foot-stiffness configurations, bounds cover all direction/error disks and height boxes; the eight corner results are not proof over all intermediate stiffnesses','Gravity generalized moment uses the nominal CAD pose; complete finite-pose gravity mapping is not yet coupled','Friction moment bound assumes normal loads are positive; positive certified load bounds make this self-consistent, but tangential force demand must independently meet friction capacity','No yaw moment, tangential compliance/history, impact or flight validation','V4 linear reference assembly, not an integrated candidate C'],witnesses=witnesses)
(R/'support_moment_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['witnesses']},ensure_ascii=False,indent=2))

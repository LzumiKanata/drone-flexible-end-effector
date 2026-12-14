"""Conditional minimax quasi-static force budget and cam-bearing loss mapping.
No measured bearing torque or validated force tolerance is asserted.
"""
from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
qmin,qmax,tau,L=.8,1.2,.1,.004
rows=[]
for slope in [0.,10.,20.,40.,60.]:
 optimum=(qmin+qmax-(1+tau)*slope*L)/2
 budget=(1-tau)*optimum-qmin
 grid=np.linspace(.7,1.1,40001);bs=np.minimum((1-tau)*grid-qmin,qmax-(1+tau)*(grid+slope*L))
 best=float(grid[np.argmax(bs)]);assert abs(best-optimum)<1.01e-5
 rows.append(dict(slope_N_m=slope,minimax_preload_N=optimum,quasistatic_additional_error_budget_N=budget,grid_check_preload_N=best,feasible=bool(budget>=0)))
old=.98;oldbudget=min((1-tau)*old-qmin,qmax-(1+tau)*(old+20*L))
opt=rows[2]
# Local geometry mapping: r increases toward the shaft, rho=R0-r. r unit mm.
r=np.linspace(0,4,401);F=opt['minimax_preload_N']+.02*r;kt=.003;th0=.6
U=opt['minimax_preload_N']*r/1000+.5*20*(r/1000)**2;theta=np.sqrt(th0**2+2*U/kt);ph=theta-th0;phip=F/(1000*kt*theta);rho=15-r;rr=1.5
pitch=np.c_[rho*np.cos(ph),rho*np.sin(ph)];v=np.c_[-np.cos(ph)-rho*np.sin(ph)*phip,-np.sin(ph)+rho*np.cos(ph)*phip];left=np.c_[-v[:,1],v[:,0]]/np.linalg.norm(v,axis=1)[:,None];profile=pitch+rr*left
# Rotate the local profile to the world contact position; derivative of cam rotation and follower motion are independent.
co=np.cos(ph);si=np.sin(ph);localx=profile[:,1];localz=-profile[:,0]
worldx=co*localx+si*localz;worldz=-si*localx+co*localz
# Tangent in the XZ world plane. Cam angular velocity is +Y*phip.
tx=v[:,1];tz=-v[:,0];twx=co*tx+si*tz;twz=-si*tx+co*tz;norm=np.sqrt(twx**2+twz**2);twx/=norm;twz/=norm
camvx=phip*worldz;camvz=-phip*worldx
relative_tangent=(camvx*twx+(camvz-1)*twz)
roller_coeff=np.abs(relative_tangent)/rr
summary=dict(assumptions=dict(force_window_N=[qmin,qmax],force_law_multiplicative_tolerance=tau,stroke_m=L,static_error_is_bidirectional=True),preload_formula='F0* = [Qmin + Qmax - (1+tau)*slope*L]/2',budget_formula='B* = (1-tau)*F0* - Qmin',slope20_minimax=opt,previous_preload_N=old,previous_budget_N=oldbudget,budget_change_N=opt['quasistatic_additional_error_budget_N']-oldbudget,shaft_torque_coefficient_max_per_mm=float(phip.max()),roller_torque_coefficient_max_per_mm=float(roller_coeff.max()),loss_constraint='guide_force_N + max(dphi/dr)*shaft_bearing_torque_Nmm + max(relative_contact_speed/roller_radius)*roller_bearing_torque_Nmm <= B*',guide_0p02_example_shaft_only_torque_limit_Nmm=float((opt['quasistatic_additional_error_budget_N']-.02)/phip.max()),guide_0p02_example_roller_only_torque_limit_Nmm=float((opt['quasistatic_additional_error_budget_N']-.02)/roller_coeff.max()),limitations=['Independent worst-case sufficient certificate; assumes symmetric additive quasi-static error and multiplicative force law error','No measured guide friction or bearing torque; examples use hypothetical 0.02 N guide friction','Dynamic contact peaks, stick-slip, end compliance, tilt and force-signal requirements need separate checks','Rolling loss mapped from relative contact velocity; not a sliding friction coefficient'])
(R/'friction_budget_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
with (R/'friction_budget_candidates.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
with (R/'cam_loss_coefficients.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['retraction_mm','shaft_torque_coefficient_per_mm','roller_torque_coefficient_per_mm','force_N'])
 w.writerows(zip(r,phip,roller_coeff,F))
print(json.dumps(summary,ensure_ascii=False,indent=2))

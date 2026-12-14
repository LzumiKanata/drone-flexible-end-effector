"""Compare conditional pitch-curve families using analytical derivatives.
Preloaded linear low-slope force laws are geometric hypotheses, not validated replacements.
"""
from pathlib import Path
import sys,json,csv,itertools
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));import numpy as np

def audit(kind,base_mm,kt,theta0,f0=0.,slope=20.):
 r=np.linspace(0,5,5001);si=r/1000
 if kind=='previous':
  F=.98*np.tanh(si/.00025)+20*si
  Fp=.98/.25/np.cosh(r/.25)**2+.02
  U=.98*.00025*(np.logaddexp(si/.00025,-si/.00025)-np.log(2))+10*si**2
 else:F=f0+slope*si;Fp=np.full_like(r,slope/1000);U=f0*si+.5*slope*si**2
 th=np.sqrt(theta0**2+2*U/kt);ph=th-theta0;tp=F/(1000*kt*th);tpp=Fp/(1000*kt*th)-F*tp/(1000*kt*th**2);rho=base_mm+r
 c=np.cos(ph);s=np.sin(ph);dx=c-rho*s*tp;dy=s+rho*c*tp
 ddx=-2*s*tp-rho*c*tp**2-rho*s*tpp;ddy=2*c*tp-rho*s*tp**2+rho*c*tpp
 curvature=(dx*ddy-dy*ddx)/np.maximum((dx**2+dy**2)**1.5,1e-30)
 rad=1/np.maximum(abs(curvature),1e-30)
 pressure=np.degrees(np.arctan2(1,rho*tp))
 mask=r<=4.;offsetfactor=1-1.5*curvature
 return dict(law=kind,base_radius_mm=base_mm,torsion_k_Nm_rad=kt,initial_angle_rad=theta0,preload_N=f0,slope_N_m=slope,max_pressure_0_4_deg=float(max(pressure[mask])),min_curvature_radius_0_4_mm=float(min(rad[mask])),min_offset_factor_R1p5_0_4=float(min(offsetfactor[mask])),force_min_0_4_N=float(min(F[mask])),force_max_0_4_N=float(max(F[mask])),rotation_0_4_deg=float(np.degrees(ph[np.flatnonzero(mask)[-1]])),geometric_candidate_pass=bool(max(pressure[mask])<=30 and min(offsetfactor[mask])>.2 and min(F[mask])>=.8 and max(F[mask])<=1.2))
rows=[audit('previous',8,.004,.5)]
for base,kt,th,f0,slope in itertools.product([8.,10.,12.],[.002,.003,.004],[.4,.5,.6],[.85,.9,.95],[20.,40.]):rows.append(audit('preloaded_low_slope',base,kt,th,f0,slope))
with (R/'cam_candidate_screen.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
passed=[r for r in rows[1:] if r['geometric_candidate_pass']]
# Prefer smaller radial package, then smaller spring energy stiffness and angular stroke.
passed.sort(key=lambda r:(r['base_radius_mm'],r['torsion_k_Nm_rad'],r['rotation_0_4_deg']))
summary=dict(previous=rows[0],screened=len(rows)-1,geometric_pass=len(passed),candidate=passed[0] if passed else None,limitations=['Preload requires a retained extension stop and a redefined free equilibrium','Local curvature and pressure only: global self intersections, bearing, spring geometry and assembly remain unchecked','No dynamic advantage is claimed from this geometric screening'])
(R/'cam_candidate_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))
# Density-based module mass audit; this is not measured mass/inertia.
parts=json.loads((R.parent/'final40/cad/bom.json').read_text());mass={}
for p in parts:mass[p['module']]=mass.get(p['module'],0)+p['geometric_mass_g']
fixed=mass.get('fixed',0);moving=sum(mass.values())-fixed
report=dict(module_geometric_mass_g=mass,total_geometric_mass_g=sum(mass.values()),moving_geometric_mass_g=moving,old_tip_mass_range_g=[50,150],old_nominal_tip_mass_g=80,notes=['Density estimates exclude cables, couplant and purchased component details','Translation/rotation equivalent mass must be mapped by actual joints; a lumped sum is not the full mass matrix','Do not equate rendering material with measured material density'])
(R/'mass_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))

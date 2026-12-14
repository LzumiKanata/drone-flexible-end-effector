"""Geometric audit of the existing working pitch curve; not manufacturing validation."""
from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
rows=list(csv.DictReader((R.parent/'research_v3/results/cam_pitch_curve.csv').open()))
t=np.array([float(v['angle_rad']) for v in rows]);p=np.array([[float(v['pitch_x_mm']),float(v['pitch_y_mm'])] for v in rows]);x=np.array([float(v['retraction_mm']) for v in rows])
# Exclude the singular zero-force point and derivative endpoint effects.
v=np.gradient(p,t,axis=0,edge_order=2);a=np.gradient(v,t,axis=0,edge_order=2)
cross=v[:,0]*a[:,1]-v[:,1]*a[:,0];speed=np.linalg.norm(v,axis=1);k=cross/np.maximum(speed**3,1e-20)
radius=1/np.maximum(abs(k),1e-20)
work=(x>=.5)&(x<=3.99);entry=(x>=.005)&(x<.5)
left=np.c_[-v[:,1],v[:,0]]/speed[:,None]
# Inner profile is left-normal offset for this positively oriented curve.
checks=[]
for r in [.5,1.,1.5,2.]:
 offset=p+r*left;factor=1-r*k
 checks.append(dict(roller_radius_mm=r,min_regular_offset_factor_work=float(factor[work].min()),work_offset_cusp_possible=bool(np.any(factor[work]<=0)),min_regular_offset_factor_entry=float(factor[entry].min()),entry_offset_cusp_possible=bool(np.any(factor[entry]<=0))))
pa=np.array([float(v['pressure_angle_deg']) for v in rows]);i=np.flatnonzero(work)[np.argmin(radius[work])]
summary=dict(source='work/research_v3/results/cam_pitch_curve.csv',units='mm, rad, deg',working_interval_mm=[.5,3.99],work_min_abs_curvature_radius_mm=float(radius[work].min()),work_min_radius_at_retraction_mm=float(x[i]),work_max_pressure_angle_deg=float(pa[work].max()),entry_max_pressure_angle_deg=float(pa[entry].max()),roller_checks=checks,limitations=['Only local 2D offset regularity; not global self-intersection, stress, wear or solid manufacture','Entry below 0.5 mm was excluded from the prior working law; separate entry or preload architecture is required','End derivatives are excluded; exact CAD curvature and independent geometric verification remain required'])
(R/'cam_geometry_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))

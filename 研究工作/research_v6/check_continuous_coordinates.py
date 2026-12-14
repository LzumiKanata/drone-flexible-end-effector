"""Independent full homogeneous transforms versus reduced relative-motion frames."""
from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
SRC=R.parent/'final40/cad';ring=cq.importers.importStep(str(R/'outer_gimbal_h6p0.step')).val();bom=json.loads((SRC/'bom.json').read_text())
selection=['03_axial_carriage','Y_fixed_frame','40_gimbal_yoke','43_X_trunnion_-1','42_inner_gimbal','50_three_point_footplate','56_probe_plunger']
shapes=[(b['name'],b['module'],cq.importers.importStep(str(SRC/'parts'/(b['name']+'.step'))).val()) for b in bom if b['name'] in selection]
def trans(x,y,z):
 t=np.eye(4);t[:3,3]=[x,y,z];return t
def rot(a,axis):
 c,s=np.cos(a),np.sin(a);t=np.eye(4)
 if axis=='x':t[:3,:3]=[[1,0,0],[0,c,-s],[0,s,c]]
 else:t[:3,:3]=[[c,0,s],[0,1,0],[-s,0,c]]
 return trans(0,0,25)@t@trans(0,0,-25)
def move(shape,t):
 transform=gp_Trsf();transform.SetValues(*[float(v) for v in t[:3,:].ravel()])
 return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped,transform,True).Shape())
rng=np.random.default_rng(2026120901);out=[]
for i in range(24):
 x,y=rng.uniform(-3,3,2);z=rng.uniform(0,12);ax,ay=rng.uniform(-np.deg2rad(12),np.deg2rad(12),2);q=rng.uniform(0,5)
 tx=trans(x,y,z);rx=rot(ax,'x');ry=rot(ay,'y');rp=tx@rx
 for name,mod,sh in shapes:
  if mod=='normal':sp=trans(0,0,z);ra=trans(x,y,0)@rx;sb=np.eye(4)
  elif mod=='x_carriage':sp=trans(x,0,z);ra=trans(0,y,0)@rx;sb=np.eye(4)
  elif mod=='y_carriage':sp=tx;ra=rx;sb=np.eye(4)
  elif mod=='tilt_x':sp=rp;ra=np.eye(4);sb=np.eye(4)
  elif mod=='tilt_xy':sp=tx@rx@ry;ra=np.eye(4);sb=ry
  elif mod=='probe_carriage':sp=tx@rx@ry@trans(0,0,q);ra=np.eye(4);sb=ry@trans(0,0,q)
  else:raise ValueError(mod)
  full=move(ring,rp).distance(move(sh,sp));reduced=move(ring,ra).distance(move(sh,sb));error=abs(full-reduced)
  out.append({'scenario':i,'component':name,'module':mod,'distance_full_mm':full,'distance_reduced_mm':reduced,'difference_mm':error})
assert max(v['difference_mm'] for v in out)<1e-6
with (R/'continuous_kinematics_checks.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
report={'owner':'项目团队','seed':2026120901,'random_poses':24,'pairs_per_pose':len(shapes),'checks':len(out),'max_distance_difference_mm':max(v['difference_mm'] for v in out),'method':'Direct homogeneous-transform CAD distances versus reduced common-motion frames','not_a_manufacturing_or_solver_error_bound':True}
(R/'continuous_kinematics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))

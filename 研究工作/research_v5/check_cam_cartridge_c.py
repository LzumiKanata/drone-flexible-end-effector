from pathlib import Path
import json,csv,sys,itertools
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));import cadquery as cq
import numpy as np
O=R/'cam_cartridge_c';P=json.loads((O/'parameters.json').read_text());meta=json.loads((O/'bom.json').read_text());base=[]
for row in meta:base.append((row,cq.importers.importStep(str(O/'parts'/(row['name']+'.step'))).val()))
checks=[]
for r in np.linspace(0,4,9):
 theta=np.sqrt(P['initial_spring_angle_rad']**2+2*(P['preload_N']*r/1000+.5*P['slope_N_m']*(r/1000)**2)/P['spring_k_Nm_rad']);angle=float((theta-P['initial_spring_angle_rad'])*180/np.pi)
 parts=[]
 for row,shape in base:
  if row['module']=='cam':shape=shape.rotate((0,0,36),(0,1,36),angle)
  elif row['module']=='plunger':shape=shape.translate((0,0,float(r)))
  if row['module']=='spring':continue # torsion deformation not represented by rigid-body transforms.
  parts.append((row['name'],shape,shape.BoundingBox()))
 overlaps=[]
 for (a,sa,ba),(b,sb,bb) in itertools.combinations(parts,2):
  if any(getattr(ba,k+'max')<=getattr(bb,k+'min')+1e-6 or getattr(bb,k+'max')<=getattr(ba,k+'min')+1e-6 for k in ['x','y','z']):continue
  volume=sa.intersect(sb).Volume()
  if volume>.0001:overlaps.append(dict(a=a,b=b,overlap_mm3=volume))
 cam=next(sh for n,sh,_ in parts if n=='01_working_cam');roller=next(sh for n,sh,_ in parts if n=='13_roller')
 checks.append(dict(retraction_mm=float(r),cam_angle_deg=angle,cam_roller_gap_mm=cam.distance(roller),overlaps=overlaps))
 print(float(r),angle,'gap',checks[-1]['cam_roller_gap_mm'],'overlaps',len(overlaps),flush=True)
(O/'motion_check.json').write_text(json.dumps(checks,indent=2))

static=[]
spring=next(sh for row,sh in base if row['module']=='spring')
for row,sh in base:
 if row['module']=='spring':continue
 v=spring.intersect(sh).Volume()
 if v>.00001:static.append(dict(part=row['name'],volume_mm3=v))
(O/'spring_home_interference.json').write_text(json.dumps(static,indent=2));print('spring nominal overlaps',static,flush=True)

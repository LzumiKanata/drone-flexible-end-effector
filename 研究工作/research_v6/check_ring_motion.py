"""V6 ring-only revision: separate from the frozen meeting snapshot."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
SRC=R.parent/'final40/cad';BOM=json.loads((SRC/'bom.json').read_text());others=[]
for row in BOM:
 if row['name']=='41_outer_gimbal' or 'coil' in row['name']:continue
 others.append((row['name'],row['module'],cq.importers.importStep(str(SRC/'parts'/(row['name']+'.step'))).val()))
def make_ring(height):
 shape=cq.Workplane('XY').workplane(offset=25-height/2).circle(18).circle(14).extrude(height).val()
 return shape.cut(cq.Solid.makeCylinder(1.5,50,cq.Vector(-25,0,25),cq.Vector(1,0,0))).cut(cq.Solid.makeCylinder(2.1,50,cq.Vector(0,-25,25),cq.Vector(0,1,0)))
poses=[('home',0,0,0,0,0),('normal_limit',12,0,0,0,0),('x_limit',0,3,0,0,0),('y_limit',0,0,3,0,0),('tilt_x+',0,0,0,12,0),('tilt_x-',0,0,0,-12,0),('tilt_y+',0,0,0,0,12),('tilt_y-',0,0,0,0,-12),('combined',6,2,2,8.485,8.485),('probe_half',0,0,0,0,0),('probe_limit',0,0,0,0,0)]
def pose(shape,module,label,z,x,y,rx,ry):
 if module=='probe_carriage':shape=shape.translate((0,0,2.8 if label=='probe_half' else 5 if label=='probe_limit' else 0))
 if module in ['tilt_xy','probe_carriage']:shape=shape.rotate((0,0,25),(0,1,25),ry).rotate((0,0,25),(1,0,25),rx)
 if module=='tilt_x':shape=shape.rotate((0,0,25),(1,0,25),rx)
 if module!='fixed':shape=shape.translate((x if module in ['x_carriage','y_carriage','tilt_x','tilt_xy','probe_carriage'] else 0,y if module in ['y_carriage','tilt_x','tilt_xy','probe_carriage'] else 0,z))
 return shape
ring=make_ring(6.);assert ring.isValid() and len(ring.Solids())==1
cq.exporters.export(ring,str(R/'outer_gimbal_h6p0.step'))
checks=[]
for spec in poses:
 rr=pose(ring,'tilt_x',*spec);bb=rr.BoundingBox();hits=[];tested=0
 for name,mod,s in others:
  s=pose(s,mod,*spec);b=s.BoundingBox()
  if any(getattr(bb,k+'max')<getattr(b,k+'min') or getattr(b,k+'max')<getattr(bb,k+'min') for k in ['x','y','z']):continue
  tested+=1;volume=rr.intersect(s).Volume()
  if volume>1e-6:hits.append({'component':name,'volume_mm3':volume})
 checks.append({'pose':spec[0],'bounding_box_filtered_intersections':tested,'overlaps_over_1e_6_mm3':hits});print(spec[0],len(hits),flush=True)
# Update only this body's nominal kinetic contribution, retaining the established coordinate convention.
mass_audit=json.loads((R.parent/'research_v5/mass_properties/mass_matrix_audit.json').read_text())
old=next(b for b in json.loads((R.parent/'research_v5/mass_properties/rigid_bodies.json').read_text()) if b['name']=='41_outer_gimbal')
new={'mass_kg':ring.Volume()*.0027/1000,'center_m':(np.array(ring.Center().toTuple())*.001).tolist(),'centroid_inertia_kg_m2':(np.array(cq.Shape.matrixOfInertia(ring))*.0027*1e-9).tolist()}
def contribution(body):
 jv=np.zeros((3,7));jv[:,1]=[0,0,1];jv[:,2]=[1,0,0];jv[:,3]=[0,1,0];jv[:,5]=np.cross([1,0,0],np.array(body['center_m'])-[0,0,.025])
 jw=np.zeros((3,7));jw[:,5]=[1,0,0]
 return body['mass_kg']*jv.T@jv+jw.T@np.array(body['centroid_inertia_kg_m2'])@jw
delta=contribution(new)-contribution(old);matrix=np.array(mass_audit['nominal_mass_matrix'])+delta
report={'owner':'项目团队','candidate_height_mm':6,'nominal_y_bore_ligament_mm':.9,'old_component_solids':2,'new_component_solids':1,'added_mass_g':(new['mass_kg']-old['mass_kg'])*1000,'new_ring_mass_properties':new,'delta_nominal_mass_matrix':delta.tolist(),'revised_nominal_mass_matrix':matrix.tolist(),'positive_definite':bool(np.linalg.eigvalsh(matrix).min()>0),'motion_checks':checks,'limitations':['Ring-only change to the V4 reference; frozen meeting files are unchanged','Eleven discrete configurations, not continuous collision or tolerance proof','Coils are excluded from these collision checks, as in the source motion audit','0.9 mm nominal ligament is geometric remaining material, not verified allowable strength','Actual material, machining, bore fit, stiffness, fatigue and complete dynamics require further validation','Earlier scenario data retain the earlier mass/inertia; they are not results for this revision']}
(R/'ring_motion_and_inertia.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('MASS_CHANGE_G',report['added_mass_g'])

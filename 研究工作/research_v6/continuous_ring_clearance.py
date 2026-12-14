"""Continuous parameter-cell separation for the V6 outer ring, not a manufacturing certificate."""
from pathlib import Path
import sys,json,math,hashlib,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
SRC=R.parent/'final40/cad';BOM=json.loads((SRC/'bom.json').read_text());ring=cq.importers.importStep(str(R/'outer_gimbal_h6p0.step')).val()
ANGLE=math.radians(12);GUARD=.005;EPS_VOLUME=1e-6;MAX_DEPTH=16;REFINEMENT_TARGET=.05
rad=18.;half=3.;ry_envelope=math.hypot(rad,half);z_envelope=half*math.cos(ANGLE)+rad*math.sin(ANGLE)
base_box=[(-rad,rad),(-ry_envelope,ry_envelope),(25-z_envelope,25+z_envelope)]
results=[];leaves=[];sample_checks=[]
def bbox_gap(a,b):
 return math.sqrt(sum(max(a[i][0]-b[i][1],b[i][0]-a[i][1],0.)**2 for i in range(3)))
def shape_box(s):
 b=s.BoundingBox();return [(b.xmin,b.xmax),(b.ymin,b.ymax),(b.zmin,b.zmax)]
def angular_radius(s,axis):
 b=shape_box(s);coords=[0,2] if axis=='y' else [1,2]
 return math.hypot(max(abs(b[coords[0]][0]),abs(b[coords[0]][1])),max(abs(b[2][0]-25),abs(b[2][1]-25)))
def certify_angle(name,s,axis,moving_ring=False):
 radius=angular_radius(ring if moving_ring else s,axis);pending=[(-ANGLE,ANGLE,0)];lowers=[];calls=0;unresolved=[];overlaps=[]
 while pending:
  lo,hi,depth=pending.pop();center=(lo+hi)/2;degree=math.degrees(center)
  moving=(ring if moving_ring else s).rotate((0,0,25),(0,1,25) if axis=='y' else (1,0,25),degree)
  aa,bb=(moving,s) if moving_ring else (ring,moving)
  distance=aa.distance(bb);calls+=1
  motion=2*radius*math.sin((hi-lo)/4);bound=distance-motion-GUARD
  if bound>REFINEMENT_TARGET:
   lowers.append(bound);leaves.append({'component':name,'angle_lo_deg':math.degrees(lo),'angle_hi_deg':math.degrees(hi),'sample_distance_mm':distance,'motion_bound_mm':motion,'guard_mm':GUARD,'lower_bound_mm':bound});continue
  if distance<GUARD:
   v=aa.intersect(bb).Volume()
   if v>EPS_VOLUME:overlaps.append({'angle_deg':degree,'overlap_mm3':v});continue
  if depth==MAX_DEPTH:unresolved.append({'angle_lo_deg':math.degrees(lo),'angle_hi_deg':math.degrees(hi),'bound_mm':bound});continue
  pending.extend([(lo,center,depth+1),(center,hi,depth+1)])
 return {'method':'angular_cells_with_rigid_motion_bound','axis':axis,'radius_bound_mm':radius,'distance_calls':calls,'leaf_count':len(lowers),'lower_bound_mm':min(lowers) if lowers else None,'unresolved':unresolved,'overlaps':overlaps,'separated':not unresolved and not overlaps}
for row in BOM:
 name=row['name'];mod=row['module']
 if name=='41_outer_gimbal':continue
 s=cq.importers.importStep(str(SRC/'parts'/(name+'.step'))).val();bb=shape_box(s)
 if mod=='tilt_x':
  overlap=ring.intersect(s).Volume();result={'method':'shared_rigid_motion','overlap_mm3':overlap,'distance_mm':ring.distance(s),'no_interpenetration_in_declared_model':overlap<=EPS_VOLUME,'positive_clearance_claim':False}
 elif mod in ['fixed','normal','x_carriage','y_carriage']:
  tr={'fixed':[(-3,3),(-3,3),(0,12)],'normal':[(-3,3),(-3,3),(0,0)],'x_carriage':[(0,0),(-3,3),(0,0)],'y_carriage':[(0,0),(0,0),(0,0)]}[mod]
  envelope=[(base_box[i][0]+tr[i][0],base_box[i][1]+tr[i][1]) for i in range(3)];gap=bbox_gap(envelope,bb)-GUARD
  if gap>0:result={'method':'global_swept_cylinder_AABB','lower_bound_mm':gap,'separated':True}
  elif mod=='y_carriage':result=certify_angle(name,s,'x',moving_ring=True)
  else:result={'method':'unresolved_translation_box','separated':False,'lower_bound_mm':gap}
 else:
  # Common Rx and upstream translations cancel; only relative Ry remains.
  # Probe travel is applied along local Z before Ry, as in the declared CAD kinematics.
  probe_travel=5. if mod=='probe_carriage' else 0.
  xx=max(abs(bb[0][0]),abs(bb[0][1]));yy=max(abs(bb[1][0]),abs(bb[1][1]));zz=max(abs(bb[2][0]-25),abs(bb[2][1]+probe_travel-25))
  radial_upper=math.hypot(xx+zz*math.sin(ANGLE),yy)
  radial_gap=14-radial_upper-GUARD
  if radial_gap>0:result={'method':'inner_bore_radial_envelope','radial_upper_mm':radial_upper,'probe_travel_mm':[0,probe_travel],'lower_bound_mm':radial_gap,'separated':True}
  elif name=='50_three_point_footplate':
   gap=7-half*math.cos(ANGLE)-rad*math.sin(ANGLE)
   result={'method':'rotated_support_plane','distance_lower_formula':'7 - 3*cos(12deg) - 18*sin(12deg)','nominal_analytic_lower_mm':gap,'lower_bound_mm':gap-GUARD,'separated':gap>GUARD}
   for degree in [-12.,0.,12.]:
    sh=s.rotate((0,0,25),(0,1,25),degree);d=ring.distance(sh);v=ring.intersect(sh).Volume();analytic=7-half*math.cos(math.radians(degree))-rad*abs(math.sin(math.radians(degree)))
    assert d+GUARD>=analytic
    sample_checks.append({'angle_deg':degree,'native_distance_mm':d,'support_plane_lower_mm':analytic,'overlap_mm3':v})
  elif mod=='probe_carriage':result={'method':'unresolved_probe_sweep','separated':False,'radial_gap_mm':radial_gap}
  else:result=certify_angle(name,s,'y')
 results.append({'component':name,'module':mod,**result});print(name,result['method'],result.get('separated',result.get('no_interpenetration_in_declared_model')),flush=True)
# Deliberate thicker counterexample checks that the support-plane constraint has physical effect.
foot=cq.importers.importStep(str(SRC/'parts/50_three_point_footplate.step')).val();h=7.
thick=cq.Workplane('XY').workplane(offset=25-h/2).circle(18).circle(14).extrude(h).val()
thick=thick.cut(cq.Solid.makeCylinder(1.5,50,cq.Vector(-25,0,25),cq.Vector(1,0,0))).cut(cq.Solid.makeCylinder(2.1,50,cq.Vector(0,-25,25),cq.Vector(0,1,0)))
counter=[]
for degree in [-12.,12.]:
 fs=foot.rotate((0,0,25),(0,1,25),degree);counter.append({'ring_height_mm':7.,'angle_deg':degree,'support_plane_bound_mm':7-3.5*math.cos(ANGLE)-18*math.sin(ANGLE),'overlap_mm3':thick.intersect(fs).Volume()})
summary={'owner':'项目团队','scope':'Only pairs involving the revised V6 outer ring, not all assembly pairs','declared_domains':{'normal_travel_mm':[0,12],'x_slide_mm':[-3,3],'y_slide_mm':[-3,3],'Rx_deg':[-12,12],'Ry_deg':[-12,12],'probe_travel_mm':[0,5]},'numerical_distance_guard_mm':GUARD,'checked_pairs':len(results),'positive_clearance_pairs':sum(r.get('separated',False) for r in results),'shared_motion_pairs':sum(r['method']=='shared_rigid_motion' for r in results),'unresolved_pairs':[r['component'] for r in results if not r.get('separated',r.get('no_interpenetration_in_declared_model',False))],'cell_count':len(leaves),'footplate_independent_samples':sample_checks,'thicker_counterexample':counter,'results':results,'limitations':['Numerical CAD distance oracle with an assumed 0.005 mm guard; not interval-certified error bounds for the Open CASCADE solver','Only the declared rigid motion chain and this ring are covered; other assembly pairs and deforming springs are not certified','Manufacturing tolerances, axis misalignment, elastic deformation, wear and strength remain unverified','Positive nominal separation does not imply a manufacturing clearance allowance or flight validation','The +/-12 degree independent-axis box conservatively includes the intended combined-tilt domain']}
(R/'continuous_ring_clearance.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
if leaves:
 with (R/'continuous_ring_cells.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=leaves[0]);w.writeheader();w.writerows(leaves)
print('SUMMARY',json.dumps({k:v for k,v in summary.items() if k not in ['results','limitations']},ensure_ascii=False))

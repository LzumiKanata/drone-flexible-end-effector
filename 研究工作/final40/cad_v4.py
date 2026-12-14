"""Parametric research assembly, mm; excludes manufacturing approval.
Normal spring/centering targets come from reproducible study.json.
"""
from pathlib import Path
import sys,json,math,csv
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
OUT=ROOT/'cad';OUT.mkdir(exist_ok=True);(OUT/'parts').mkdir(exist_ok=True)
S=json.loads((ROOT.parent/'research_v3/results/summary.json').read_text());P=dict(k=S['best']['kn'],c=S['best']['cn'],preload=S['best']['preload'],kt=S['best']['kt'])
parts=[];meta=[]
COL={'Al':(.63,.69,.75),'Steel':(.27,.31,.35),'Spring':(.72,.47,.16),'Polymer':(.10,.40,.48),'Rubber':(.14,.16,.18),'Sensor':(.24,.30,.40)}
DENS={'Al':.00270,'Steel':.00785,'Spring':.00785,'Polymer':.00125,'Rubber':.00115,'Sensor':.00270} # g/mm3 geometry-only

def add(name,shape,mat='Al',module='fixed',note=''):
 sh=shape.val() if isinstance(shape,cq.Workplane) else shape
 assert sh.isValid(),name
 parts.append((name,sh,mat,module));meta.append(dict(name=name,module=module,material=mat,volume_mm3=sh.Volume(),geometric_mass_g=sh.Volume()*DENS[mat],valid=sh.isValid(),note=note))
 return sh

def cyl(r,z,h,x=0,y=0):return cq.Workplane('XY').workplane(offset=z).center(x,y).circle(r).extrude(h)
def holes(shape,pts,r,z,h):return shape.cut(cq.Workplane('XY').workplane(offset=z).pushPoints(pts).circle(r).extrude(h))
def box(w,d,h,z,x=0,y=0):return cq.Workplane('XY').box(w,d,h).translate((x,y,z+h/2))
def rod_axis(r,l,center,axis):
 return cq.Solid.makeCylinder(r,l,cq.Vector(*center),cq.Vector(*axis))
def coil(name,center,z,length,diam,wire,turns,axis=(0,0,1),module='normal'):
 helix=cq.Wire.makeHelix(length/turns,length,diam/2)
 shape=cq.Workplane('XZ').center(diam/2,0).circle(wire/2).sweep(cq.Workplane().add(helix),isFrenet=True).val()
 if axis==(1,0,0):shape=shape.rotate((0,0,0),(0,1,0),90)
 if axis==(0,1,0):shape=shape.rotate((0,0,0),(1,0,0),-90)
 add(name,shape.translate((center[0],center[1],z)),'Spring',module)

ang=np.deg2rad([90,210,330]);spr=[(27*float(np.cos(x)),27*float(np.sin(x))) for x in ang]
stops=[(41*math.cos(math.radians(a)),41*math.sin(math.radians(a))) for a in [30,150,270]]
mount=[(42*math.cos(math.radians(a)),42*math.sin(math.radians(a))) for a in [0,60,120,180,240,300]]
top=cyl(50,90,3).cut(cyl(9,89,5));top=holes(top,mount,2.2,89,5);top=holes(top,spr,1.6,89,5);top=holes(top,stops,1.6,89,5)
light=[(33*math.cos(math.radians(a)),33*math.sin(math.radians(a))) for a in [30,150,270]]
top=holes(top,light,7,89,5);top=holes(top,[(35,0)],4.7,89,5);add('01_upper_mounting_plate',top,module='fixed')
ad=cyl(20,93,8).cut(cyl(9,92,10));ad=holes(ad,[(14,0),(-14,0),(0,14),(0,-14)],1.7,92,10);add('02_payload_adapter',ad,module='fixed')
carrier=cyl(39,59,3).cut(cyl(8,58,5))
for x,y in stops:carrier=carrier.union(cyl(5,59,3,x,y))
carrier=holes(carrier,spr+stops,1.8,58,5);add('03_axial_carriage',carrier,module='normal')
# Single central bearing is the primary guide; spring rods have clearance.
add('04_guide_shaft',cyl(4,62,47),'Steel','normal');add('05_guide_bushing',cyl(6,84,17).cut(cyl(4.075,83,19)),'Polymer','fixed','ID8.15 / shaft8; diametral clearance0.15')
add('06_shaft_mount',cyl(8,61.9,5).cut(cyl(4.02,61,7)),module='normal')
wire_n=(8*6**3*8*(P['k']/3000)/79000)**.25
for i,(x,y) in enumerate(spr):
 add(f'10_{i}_spring_guide',cyl(1.5,78,15,x,y),'Steel','fixed')
 add(f'11_{i}_lower_spring_seat',cyl(4.2,62,2,x,y).cut(cyl(1.8,61,4,x,y)),module='normal')
 add(f'12_{i}_upper_spring_seat',cyl(4.2,88,2,x,y).cut(cyl(1.6,87,4,x,y)),module='fixed')
 coil(f'13_{i}_normal_coil',(x,y),64,24,6,wire_n,10,module='normal')
for i,(x,y) in enumerate(stops):
 add(f'20_{i}_shoulder_stop',cyl(1.5,56,37,x,y),'Steel','fixed')
 add(f'21_{i}_extension_retainer',cyl(3.5,56,3,x,y).cut(cyl(1.55,55,5,x,y)),'Steel','fixed')
 add(f'22_{i}_compression_collar',cyl(3.5,74,3,x,y).cut(cyl(1.55,73,5,x,y)),'Polymer','fixed','12 mm nominal incremental axial stroke')
# Damper has fixed body and moving rod; nominal 12-mm overlap allowance.
x,y=35.,0.
add('25_damper_body',cyl(4.5,79,23,x,y).cut(cyl(1.65,78,21,x,y)),'Steel','fixed','Viscous rating is a target, supplier selection pending')
add('26_damper_rod',cyl(1.5,62,24,x,y),'Steel','normal')
add('27_damper_lower_eye',cyl(3,62,3,x,y).cut(cyl(1.5,61,5,x,y)),module='normal')
# X and Y cartridges: two rods and two opposed compression springs, all ends retained.
for lab,z,rot,parent,moving in [('X',52,0,'normal','x_carriage'),('Y',43.5,90,'x_carriage','y_carriage')]:
 def transform(sh):
  sh=sh.val() if isinstance(sh,cq.Workplane) else sh
  return sh.rotate((0,0,0),(0,0,1),rot)
 plate=box(64,44,3,z).cut(box(12,18,5,z-1))
 for xx in [-28,28]:
  for yy in [-14,14]:plate=plate.union(box(7,7,5,z-5,xx,yy))
 for xx in [-13.5,13.5]:
  for yy in [-8,8]:plate=plate.union(box(3,3,5,z-5,xx,yy))
 
 for yy in [-14,14]:plate=plate.cut(rod_axis(1.55,70,(-35,yy,z-3),(1,0,0)))
 if lab=='Y':plate=holes(plate,[(x,y) for x in [-9,9] for y in [-6,6]],1.3,z-1,5)
 add(lab+'_fixed_frame',transform(plate),module=parent)
 zz=z-3
 for yy in [-14,14]:add(lab+f'_rail_{yy}',transform(rod_axis(1.5,56,(-28,yy,zz),(1,0,0))),'Steel',parent)
 bridge=box(18,36,5,z-5.5)
 for yy in [-14,14]:bridge=bridge.cut(rod_axis(1.62,20,(-10,yy,zz),(1,0,0)))
 bridge=holes(bridge,[(x,y) for x in [-6,6] for y in [-9,9]],1.3,z-7,9)
 add(lab+'_moving_bridge',transform(bridge),module=moving)
 kt=P['kt'];wire_t=(8*3**3*8*(kt/2000)/79000)**.25
 # Axis-X coils constructed locally then rotated with the cartridge.
 for side in [-1,1]:
  helix=cq.Wire.makeHelix(17/10,17,1.5)
  co=cq.Workplane('XZ').center(1.5,0).circle(wire_t/2).sweep(cq.Workplane().add(helix),isFrenet=True).val().rotate((0,0,0),(0,1,0),90).translate((-26 if side<0 else 9,0,zz))
  add(lab+f'_centering_coil_{side}',transform(co),'Spring',moving)
  add(lab+f'_spring_end_{side}',transform(box(2,7,6,z-6,side*27,0)),module=parent)
 # Moving bridge attaches the next frame at its mid-section through four fasteners.
 for xx in [-6,6]:
  for yy in [-9,9]:add(lab+f'_fastener_{xx}_{yy}',transform(cyl(1.25,z-8.5,8,xx,yy)),'Steel',moving)
for xx in [-30,30]:
 for yy in [-16,16]:add(f'30_X_frame_spacer_{xx}_{yy}',cyl(2.5,55,4,xx,yy).cut(cyl(1.3,54,6,xx,yy)),module='normal')
# Retained two-axis gimbal, avoids an unretained floating ball.
yoke=box(65,16,3,35)
for xx in [-30,30]:yoke=yoke.union(box(5,12,12.5,22.5,xx,0))
yoke=yoke.cut(rod_axis(3.0,70,(-35,0,25),(1,0,0)));yoke=holes(yoke,[(x,y) for x in [-9,9] for y in [-6,6]],1.3,34,5)
add('40_gimbal_yoke',yoke,module='y_carriage')
outer=cyl(18,23,4).cut(cyl(14,22,6));outer=outer.cut(rod_axis(1.5,50,(-25,0,25),(1,0,0))).cut(rod_axis(2.1,50,(0,-25,25),(0,1,0)));add('41_outer_gimbal',outer,module='tilt_x')
inner=cyl(13.5,23,4).cut(cyl(10.7,22,6));inner=inner.cut(rod_axis(1.25,40,(0,-20,25),(0,1,0)));add('42_inner_gimbal',inner,module='tilt_xy')
for sg in [-1,1]:
 add(f'43_X_trunnion_{sg}',rod_axis(1.5,15.5,(17 if sg>0 else -32.5,0,25),(1,0,0)),'Steel','tilt_x')
 add(f'44_Y_trunnion_{sg}',rod_axis(1.25,5,(0,sg*12 if sg>0 else -17,25),(0,1,0)),'Steel','tilt_xy')
 # Torsion cartridges represent the mounting envelope; nominal rate needs calibration.
 add(f'45_X_torsion_cartridge_{sg}',rod_axis(2.8,3,(27.5 if sg>0 else -30.5,0,25),(1,0,0)).cut(rod_axis(1.6,3,(27.5 if sg>0 else -30.5,0,25),(1,0,0))),'Spring','tilt_x','Restoring element envelope only: pair target0.06 N m/rad about X; calibration pending')
for sg in [-1,1]:
 add(f'46_Y_torsion_cartridge_{sg}',rod_axis(1.95,2,(0,15 if sg>0 else -17,25),(0,1,0)).cut(rod_axis(1.3,2,(0,15 if sg>0 else -17,25),(0,1,0))),'Spring','tilt_xy','Restoring element envelope only: pair target 0.06 N m/rad about Y, calibration pending')
foot=cyl(25,16,2).cut(cyl(10,15,5));add('50_three_point_footplate',foot,'Polymer','tilt_xy')
for i,ang in enumerate([0,120,240]):
 x=20*math.cos(math.radians(ang));y=20*math.sin(math.radians(ang));add(f'51_pad_{i}',cyl(3.5,12,4,x,y),'Rubber','tilt_xy')
for ang in [30,150,270]:
 x=11.5*math.cos(math.radians(ang));y=11.5*math.sin(math.radians(ang));add(f'52_joint_standoff_{ang}',cyl(.7,18,5,x,y),'Steel','tilt_xy')
# Removable linear probe cartridge. Unloaded protrusion comes from four-contact design.
gap=S['best']['gap']*1000;front=12-gap
add('53_probe_cartridge_body',cyl(9,13,18).cut(cyl(6.3,12,21)).union(cyl(10.4,18,1).cut(cyl(6.3,17,3))),'Al','tilt_xy','Precision guide envelope; fit and friction to be measured')
add('55_probe_cartridge_cap',cyl(9,31,2).cut(cyl(2.1,30,4)),'Al','tilt_xy')
plunger=cyl(5.9,front,17-front).cut(cyl(4.9,front-1,15-front+1))
add('56_probe_plunger',plunger,'Polymer','probe_carriage')
add('57_probe_rod',cyl(2,17,12.5),'Steel','probe_carriage')
add('58_probe_retract_stop',cyl(2.25,25,1).cut(cyl(2.01,24,3)),'Steel','probe_carriage','Nominal 5mm retraction hard stop against cap')
add('59_probe_sensor_envelope',cyl(4.8,front,15-front),'Sensor','probe_carriage','Undefined sensor model: envelope only, no detection performance claim')
wire_q=(8*5.4**3*8*(S['best']['kq']/1000)/79000)**.25
coil('60_probe_compression_coil',(0,0),17.3,13.4,5.4,wire_q,10,module='probe_carriage')

add('54_probe_retain_ring',cyl(10.5,19,2).cut(cyl(9.1,18,4)),'Polymer','tilt_xy')
# Export actual B-rep, per-part STEP, and deterministic tessellations.
ass=cq.Assembly(name='BridgePassiveContact_ResearchV4')
for name,sh,mat,mod in parts:
 ass.add(sh,name=name,color=cq.Color(*COL[mat]));cq.exporters.export(sh,str(OUT/'parts'/(name+'.step')))
ass.save(str(OUT/'BridgePassiveContact_V4.step'))
with (OUT/'bill_of_materials.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(meta[0]));w.writeheader();w.writerows(meta)
params=dict(normal_k_target_N_m=P['k'],normal_c_target_Ns_m=P['c'],preload_target_N=P['preload'],lateral_k_target_N_m=P['kt'],tilt_k_target_Nm_rad=.06,normal_spring_mean_d_mm=6,normal_wire_mm=wire_n,normal_active_turns=8,normal_total_turns=10,normal_installed_length_mm=24,normal_free_length_target_mm=24+P['preload']/P['k']*1000,lateral_spring_mean_d_mm=3,lateral_wire_mm=wire_t,lateral_active_turns=8,lateral_total_turns=10,lateral_installed_length_mm=17,normal_incremental_stroke_mm=12,lateral_travel_target_mm=3,probe_stiffness_target_N_m=S['best']['kq'],probe_protrusion_mm=gap,probe_stroke_mm=5,probe_wire_mm=wire_q,probe_spring_mean_d_mm=5.4,probe_stop_radial_gap_mm=(5.4-wire_q)/2-2.25,contact_radius_mm=20,pivot_pad_distance_mm=13,modeled_solids=len(parts),geometric_mass_g=sum(m['geometric_mass_g'] for m in meta),quality='All shapes valid B-rep; sizing research model, not a manufacturing release')
(OUT/'parameters.json').write_text(json.dumps(params,indent=2));(OUT/'bom.json').write_text(json.dumps(meta,indent=2))
# Remove obsolete files from earlier task-generated versions.
current_names={n for n,_,_,_ in parts}
for stale in (OUT/'parts').glob('*.step'):
 if stale.stem not in current_names:stale.unlink()
# Triangulated geometry is shared by all CAD figures, preserving shape consistency.
cache={m['name']:m for m in json.loads((OUT/'meshes.json').read_text())} if (OUT/'meshes.json').exists() else {}
mesh=[]
for name,sh,mat,mod in parts:
 if 'coil' in name and name in cache:
  mesh.append(cache[name]);continue
 verts,tris=sh.tessellate(.12,.15);mesh.append(dict(name=name,vertices=[[v.x,v.y,v.z] for v in verts],triangles=[list(t) for t in tris],material=mat,module=mod))
(OUT/'meshes.json').write_text(json.dumps(mesh))
for label,vec in [('front',(0,-1,0)),('side',(1,0,0)),('top',(0,0,1))]:
 # Helical B-splines can fail OCC hidden-line projection; represent spring
 # geometry in the solid assembly and omit coils from these simplified views.
 svg=cq.exporters.getSVG(cq.Compound.makeCompound([x[1] for x in parts if 'coil' not in x[0]]),opts={'projectionDir':vec,'width':1200,'height':1200,'marginLeft':30,'marginTop':30,'showAxes':False,'showHidden':False,'strokeWidth':.3})
 (OUT/(label+'.svg')).write_text(svg)
print(json.dumps(params,indent=2),flush=True)

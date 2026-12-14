"""Oscillating roller-cam probe candidate; true B-rep, mm.
A decreasing pitch radius matches probe compression toward the cam shaft.
Only the limited working sector is functional; plunger stops prevent a full turn.
"""
from pathlib import Path
import sys,json,csv,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
OUT=R/'cam_cartridge';OUT.mkdir(exist_ok=True);(OUT/'parts').mkdir(exist_ok=True)
# Conditional target; preload is not yet selected by final robust dynamic optimisation.
P=dict(preload_N=.98,slope_N_m=20.,spring_k_Nm_rad=.003,initial_spring_angle_rad=.6,pitch_radius_initial_mm=15.,roller_radius_mm=1.5,stroke_mm=4.,cam_thickness_mm=3.,shaft_z_mm=36.)
r=np.linspace(0,P['stroke_mm'],401);si=r/1000;F=P['preload_N']+P['slope_N_m']*si;U=P['preload_N']*si+.5*P['slope_N_m']*si**2;k=P['spring_k_Nm_rad'];theta=np.sqrt(P['initial_spring_angle_rad']**2+2*U/k);phi=theta-theta[0];rho=P['pitch_radius_initial_mm']-r
phip=F/(1000*k*theta);phipp=(P['slope_N_m']/1000)/(1000*k*theta)-F*phip/(1000*k*theta**2)
c=np.cos(phi);s=np.sin(phi);pitch=np.c_[rho*c,rho*s]
v=np.c_[-c-rho*s*phip,-s+rho*c*phip]
a=np.c_[2*s*phip-rho*c*phip**2-rho*s*phipp,-2*c*phip-rho*s*phip**2+rho*c*phipp]
speed=np.linalg.norm(v,axis=1);normal=np.c_[-v[:,1],v[:,0]]/speed[:,None];profile=pitch+P['roller_radius_mm']*normal
curv=(v[:,0]*a[:,1]-v[:,1]*a[:,0])/speed**3
pressure=np.degrees(np.arctan2(1,rho*phip));factor=1-P['roller_radius_mm']*curv
assert min(factor)>.2
# Exact interpolated spline for the functional surface; radial connections close to a hub, not another working flank.
curve=cq.Edge.makeSpline([cq.Vector(float(x),float(y),0) for x,y in profile])
endangle=float(np.arctan2(profile[-1,1],profile[-1,0]));startangle=float(np.arctan2(profile[0,1],profile[0,0]));hub=3.5
arcpts=[cq.Vector(hub*math.cos(t),hub*math.sin(t),0) for t in np.linspace(endangle,startangle,50)]
edges=[curve,cq.Edge.makeLine(curve.endPoint(),arcpts[0]),cq.Edge.makeSpline(arcpts),cq.Edge.makeLine(arcpts[-1],curve.startPoint())]
wire=cq.Wire.assembleEdges(edges);sector=cq.Solid.extrudeLinear(wire,[],cq.Vector(0,0,3))
local=cq.Workplane().add(sector).union(cq.Workplane('XY').circle(4.1).extrude(3)).cut(cq.Workplane('XY').circle(1.55).extrude(3))
# Local XY cam plane -> global XZ, local X points downward; thickness becomes Y.
def mapcam(sh):
 sh=sh.val() if isinstance(sh,cq.Workplane) else sh
 return sh.rotate((0,0,0),(0,0,1),-90).rotate((0,0,0),(1,0,0),90).translate((0,1.5,P['shaft_z_mm']))
# Check this mapping: local (u,v,w)->(v,-w,-u), with thickness centred on Y.
parts=[];meta=[];col={'Al':(.63,.69,.75),'Steel':(.25,.29,.33),'Spring':(.70,.45,.15),'Polymer':(.08,.36,.40),'Sensor':(.22,.28,.36)}
def add(name,shape,mat,module):
 sh=shape.val() if isinstance(shape,cq.Workplane) else shape;assert sh.isValid(),name
 parts.append((name,sh,mat,module));meta.append(dict(name=name,module=module,material=mat,valid=True,volume_mm3=sh.Volume()))
def cyl_y(rad,y,length,z,x=0):return cq.Solid.makeCylinder(rad,length,cq.Vector(x,y,z),cq.Vector(0,1,0))
def box(w,d,h,x,y,z):return cq.Workplane('XY').box(w,d,h).translate((x,y,z+h/2))
def cyl_z(rad,z,length):return cq.Workplane('XY').workplane(offset=z).circle(rad).extrude(length)
add('01_working_cam',mapcam(local),'Steel','cam')
# Keyed shaft/hub connection envelope; key and actual tolerance remain to be dimensioned.
add('02_cam_shaft',cyl_y(1.5,-10,20,36),'Steel','cam')
for y in [-8.5,6.5]:
 plate=box(34,2,40,0,y+1,12).cut(cyl_y(3.05,y-.1,2.2,36))
 for x in [-13,13]:
  for z in [15,49]:plate=plate.cut(cyl_y(1.2,y-.1,2.2,z,x))
 add(f'03_side_plate_{y}',plate,'Al','fixed')
 # bearing envelope with a running clearance to shaft; real item selection remains open.
 bearing=cyl_y(3,y,2,36).cut(cyl_y(1.55,y-.1,2.2,36))
 add(f'04_shaft_bearing_{y}',bearing,'Steel','fixed')
# Bottom bridge doubles as prismatic guide, end stop and mounting interface.
bottom=box(22,13,4,0,0,12).cut(cyl_z(2.10,11,6))
for x in [-8,8]:bottom=bottom.cut(cq.Workplane('XY').workplane(offset=11).center(x,0).circle(1.3).extrude(6))
add('05_guide_bridge',bottom,'Al','fixed')
for x in [-13,13]:
 for z in [15,49]:add(f'06_tie_spacer_{x}_{z}',cyl_y(2,-6.4,12.8,z,x).cut(cyl_y(1.25,-6.5,13,z,x)),'Al','fixed')
# Sliding crosshead: bar seats on guide at zero, stops at four mm retraction.
cross=box(14,9,2,0,0,16)
for y in [-3.5,3.5]:
 arm=box(4,1.5,5.5,0,y,18).cut(cyl_y(.6,y-1,2,21))
 cross=cross.union(arm)
add('10_follower_fork',cross,'Polymer','plunger')
add('11_probe_guide_rod',cyl_z(2,7,9),'Steel','plunger')
add('12_probe_envelope',cyl_z(4,3,4),'Sensor','plunger')
add('13_roller',cyl_y(1.5,-1.5,3,21).cut(cyl_y(.6,-1.6,3.2,21)),'Steel','plunger')
add('14_roller_pin',cyl_y(.55,-4.25,8.5,21),'Steel','plunger')
for x in [-6,6]:
 for y in [-5,5]:
  stop=box(2,3,2,x,y,22)
  add(f'15_retraction_stop_{x}_{y}',stop,'Al','fixed')
# Torsion spring geometry is an envelope plus legs. Stiffness is an explicit target, not yet a material-validated spring.
helix=cq.Wire.makeHelix(.55,2.2,2.6);coil=cq.Workplane('XZ').center(2.6,0).circle(.18).sweep(cq.Workplane().add(helix),isFrenet=True).val()
coil=coil.rotate((0,0,0),(1,0,0),90).translate((0,5.6,36));add('20_torsion_spring',coil,'Spring','spring')
# Stationary anchor and rotating hub arm separate the torque load paths.
add('21_spring_anchor',cyl_y(.6,3.3,2.5,39.7,0),'Steel','fixed')
hubarm=box(2,1,4.5,0,2.7,36).cut(cyl_y(1.55,2,2,36))
add('22_spring_drive_arm',hubarm,'Steel','cam')
assembly=cq.Assembly(name='PreloadedRollerCamProbe_V5_Candidate');mesh=[]
for name,sh,mat,mod in parts:
 assembly.add(sh,name=name,color=cq.Color(*col[mat]));cq.exporters.export(sh,str(OUT/'parts'/(name+'.step')))
 vv,ff=sh.tessellate(.045,.12);mesh.append(dict(name=name,material=mat,module=mod,vertices=[[p.x,p.y,p.z] for p in vv],triangles=[list(f) for f in ff]))
assembly.save(str(OUT/'PreloadedRollerCamProbe_V5_Candidate.step'))
(OUT/'meshes.json').write_text(json.dumps(mesh));(OUT/'bom.json').write_text(json.dumps(meta,indent=2))
P.update(max_working_pressure_deg=float(max(pressure)),min_curvature_radius_mm=float(min(1/abs(curv))),min_offset_regular_factor=float(min(factor)),working_angle_deg=float(np.degrees(phi[-1])),solid_count=len(parts),package_envelope_mm=[34,20,49],status='Candidate: spring anchoring, keyed connection, fasteners and full assembly checks remain open',note='Standalone enlarged cartridge; not a drop-in replacement for V4 diameter18 mm cartridge')
(OUT/'parameters.json').write_text(json.dumps(P,indent=2))
with (OUT/'working_profile.csv').open('w') as f:
 writer=csv.writer(f);writer.writerow(['retraction_mm','force_N','cam_angle_rad','pitch_u_mm','pitch_v_mm','profile_u_mm','profile_v_mm','pressure_deg'])
 for row in zip(r,F,phi,pitch[:,0],pitch[:,1],profile[:,0],profile[:,1],pressure):writer.writerow([float(v) for v in row])
print(json.dumps(P,indent=2),flush=True)

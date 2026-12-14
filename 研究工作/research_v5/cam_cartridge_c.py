"""Oscillating roller-cam probe candidate; true B-rep, mm.
A decreasing pitch radius matches probe compression toward the cam shaft.
Only the limited working sector is functional; plunger stops prevent a full turn.
"""
from pathlib import Path
import sys,json,csv,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
OUT=R/'cam_cartridge_c';OUT.mkdir(exist_ok=True);(OUT/'parts').mkdir(exist_ok=True)
# Conditional target; preload is not yet selected by final robust dynamic optimisation.
P=dict(preload_N=.956,slope_N_m=20.,spring_k_Nm_rad=.003,initial_spring_angle_rad=.6,pitch_radius_initial_mm=15.,roller_radius_mm=2.5,stroke_mm=4.,cam_thickness_mm=3.,shaft_z_mm=36.)
r=np.linspace(-.05,P['stroke_mm']+.05,411);si=r/1000;F=P['preload_N']+P['slope_N_m']*si;U=P['preload_N']*si+.5*P['slope_N_m']*si**2;k=P['spring_k_Nm_rad'];theta=np.sqrt(P['initial_spring_angle_rad']**2+2*U/k);phi=theta-P['initial_spring_angle_rad'];rho=P['pitch_radius_initial_mm']-r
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
local=cq.Workplane().add(sector).union(cq.Workplane('XY').circle(4.1).extrude(3))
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
# D bore and matching local D shaft transmit torque; clearance is an assumption.
d_bore=cyl_y(1.55,-2,10,36).cut(box(4,11,7,3.30,3,32.5).val())
add('01_working_cam',mapcam(local).cut(d_bore),'Steel','cam')
# Keyed shaft/hub connection envelope; key and actual tolerance remain to be dimensioned.
add('02_cam_shaft',cyl_y(1.5,-10.8,22.3,36).cut(box(4,10.5,7,3.25,3,32.5).val()),'Steel','cam')
for y in [-8.5,8.8]:
 plate=box(34,2,40,0,y+1,12).cut(cyl_y(3.05,y-.1,2.2,36))
 for x in [-13,13]:
  for z in [15,49]:plate=plate.cut(cyl_y(1.2,y-.1,2.2,z,x))
 add(f'03_side_plate_{y}',plate,'Al','fixed')
 # bearing envelope with a running clearance to shaft; real item selection remains open.
 bearing=cyl_y(3,y,2,36).cut(cyl_y(1.55,y-.1,2.2,36))
 add(f'04_shaft_bearing_{y}',bearing,'Steel','fixed')
# Bottom bridge doubles as prismatic guide, end stop and mounting interface.
bottom=box(22,15.3,4,0,1.15,12).cut(cyl_z(2.10,11,6))
for x in [-8,8]:bottom=bottom.cut(cq.Workplane('XY').workplane(offset=11).center(x,0).circle(1.3).extrude(6))
add('05_guide_bridge',bottom,'Al','fixed')
for x in [-13,13]:
 for z in [15,49]:add(f'06_tie_spacer_{x}_{z}',cyl_y(2,-6.5,15.3,z,x).cut(cyl_y(1.25,-6.6,15.5,z,x)),'Al','fixed')
# Sliding crosshead: bar seats on guide at zero, stops at four mm retraction.
cross=box(14,9,2,0,0,16)
for y in [-3.5,3.5]:
 arm=box(4,1.5,5.5,0,y,18).cut(cyl_y(.6,y-1,2,21))
 cross=cross.union(arm)
add('10_follower_fork',cross,'Polymer','plunger')
add('11_probe_guide_rod',cyl_z(2,7,9),'Steel','plunger')
add('12_probe_envelope',cyl_z(4,3,4),'Sensor','plunger')
add('13_roller',cyl_y(2.5,-1.5,3,21).cut(cyl_y(.6,-1.6,3.2,21)),'Steel','plunger')
add('14_roller_pin',cyl_y(.55,-4.25,8.5,21),'Steel','plunger')
for x in [-6,6]:
 for y in [-5,6.15]:
  stop=box(2,3 if y<0 else 5.3,2,x,y,22)
  add(f'15_retraction_stop_{x}_{y}',stop,'Al','fixed')
# Torsion spring with two explicitly supported legs; spring shape is the nominal loaded geometry.
# Nominal rate relation E*d^4/(64*D*n) is in N mm/rad; hooks/end compliance and strength need calibration.
E=190000.;D=5.2;nt=4.;wire_d=(64*D*nt*(P['spring_k_Nm_rad']*1000)/E)**.25
helix=cq.Wire.makeHelix(.55,2.2,D/2)
coil=cq.Workplane('XZ').center(D/2,0).circle(wire_d/2).sweep(cq.Workplane().add(helix),isFrenet=True).val()
coil=coil.rotate((0,0,0),(1,0,0),90).translate((0,5.6,36))
# Fixed leg lies beside the coil. The second leg bends to the separate drive plate.
fixedleg=cq.Solid.makeCylinder(wire_d/2,5,cq.Vector(2.6,3.4,36),cq.Vector(0,0,1))
# Generous 2mm centreline bend radius, derived in the YZ plane.
a=cq.Vector(2.6,5.6,36);b=cq.Vector(2.6,5.6,38)
mid=cq.Vector(2.6,7.6-2/2**.5,38+2/2**.5);c0=cq.Vector(2.6,7.6,40);d=cq.Vector(2.6,8.05,40)
path=cq.Wire.assembleEdges([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,mid,c0),cq.Edge.makeLine(c0,d)])
leg=cq.Workplane('XY',origin=a.toTuple()).circle(wire_d/2).sweep(cq.Workplane().add(path),isFrenet=True).val()
add('20_torsion_spring',cq.Compound.makeCompound([coil,fixedleg,leg]),'Spring','spring')
# Fixed leg's end is supported in a hole in the anchor; actual fit/fatigue remains to be checked.
anchor=box(2,1.4,2,2.6,3.4,40).cut(cq.Solid.makeCylinder(wire_d/2+.025,2.4,cq.Vector(2.6,3.4,39.8),cq.Vector(0,0,1)))
anchor=anchor.union(box(2,4.7,1,2.6,6.45,41))
add('21_spring_anchor',anchor,'Al','fixed')
# Separate D-drive plate: two radial ligaments and an end-leg hole.
arm=cq.Workplane().add(cyl_y(2.5,7.3,.7,36)).union(box(3.5,.7,4.8,1.2,7.65,36))
arm=arm.cut(d_bore).cut(cyl_y(wire_d/2+.025,7.2,1,40,2.6))
add('22_spring_drive_arm',arm,'Steel','cam')
# Axial retention collars carry no spring torque; separate D fits carry torque.
for y in [-9.1,10.8]:
 collar=cyl_y(2.5,y,.6,36).cut(cyl_y(1.53,y-.1,.8,36))
 add(f'23_shaft_retaining_collar_{y}',collar,'Steel','cam')
# Through-studs, heads and nuts close the spacer/side-plate fastening chain.
for x in [-13,13]:
 for z in [15,49]:
  head=cq.Workplane('XY').polygon(6,4).extrude(1.5).val().rotate((0,0,0),(1,0,0),-90).translate((x,-10,z))
  stud=cyl_y(1.0,-10,22,z,x).fuse(head)
  nut=cq.Workplane('XY').polygon(6,4).extrude(1.2).val().rotate((0,0,0),(1,0,0),-90).translate((x,10.8,z)).cut(cyl_y(1.02,10.7,1.4,z,x))
  add(f'30_tie_stud_{x}_{z}',stud,'Steel','fixed');add(f'32_tie_nut_{x}_{z}',nut,'Steel','fixed')
P['torsion_wire_nominal_mm']=wire_d;P['torsion_coil_mean_d_mm']=D;P['torsion_active_turns']=nt
P['torsion_wire_modulus_assumption_MPa']=E
P['torsion_max_nominal_torque_Nmm']=P['spring_k_Nm_rad']*(P['initial_spring_angle_rad']+float(phi[-1]))*1000
C=D/wire_d;Ki=(4*C*C-C-1)/(4*C*(C-1))
P['torsion_nominal_peak_wire_bending_MPa']=Ki*32*P['torsion_max_nominal_torque_Nmm']/(math.pi*wire_d**3)
P['strength_status']='Stress estimate only; no allowable stress, fatigue certification, end-leg stiffness or manufacturing tolerance yet'
assembly=cq.Assembly(name='PreloadedRollerCamProbe_V5_Candidate');mesh=[]
for name,sh,mat,mod in parts:
 assembly.add(sh,name=name,color=cq.Color(*col[mat]));cq.exporters.export(sh,str(OUT/'parts'/(name+'.step')))
 vv,ff=sh.tessellate(.045,.12);mesh.append(dict(name=name,material=mat,module=mod,vertices=[[p.x,p.y,p.z] for p in vv],triangles=[list(f) for f in ff]))
assembly.save(str(OUT/'PreloadedRollerCamProbe_V5_Candidate.step'))
(OUT/'meshes.json').write_text(json.dumps(mesh));(OUT/'bom.json').write_text(json.dumps(meta,indent=2))
P.update(profile_overtravel_mm=[-.05,4.05],max_working_pressure_deg=float(max(pressure[(r>=-1e-8)&(r<=4+1e-8)])),min_curvature_radius_mm=float(min(1/abs(curv))),min_offset_regular_factor=float(min(factor)),working_angle_deg=float(np.degrees(np.interp(4,r,phi))),solid_count=len(parts),package_envelope_mm=[34,23,49],status='Candidate C: 2.5mm roller and compensated cam, small profile overtravel added; interface/material/finite sweep validation remains',note='Standalone enlarged cartridge; not a drop-in replacement for V4 diameter18 mm cartridge')
(OUT/'parameters.json').write_text(json.dumps(P,indent=2))
with (OUT/'working_profile.csv').open('w') as f:
 writer=csv.writer(f);writer.writerow(['retraction_mm','force_N','cam_angle_rad','pitch_u_mm','pitch_v_mm','profile_u_mm','profile_v_mm','pressure_deg'])
 for row in zip(r,F,phi,pitch[:,0],pitch[:,1],profile[:,0],profile[:,1],pressure):writer.writerow([float(v) for v in row])
print(json.dumps(P,indent=2),flush=True)

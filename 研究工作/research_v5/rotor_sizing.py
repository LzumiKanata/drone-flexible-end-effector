"""B-rep sizing of roller radius under the existing crosshead clearance.
Compares reflected cam inertia and roller bearing loss kinematics, not full-system performance.
"""
from pathlib import Path
import sys,csv,json,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
B=R/'cam_cartridge_b';P=json.loads((B/'parameters.json').read_text());I=json.loads((R/'reflected_inertia_summary.json').read_text());data=list(csv.DictReader((B/'working_profile.csv').open()))
pitch=np.array([[float(r['pitch_u_mm']),float(r['pitch_v_mm'])] for r in data]);prior=np.array([[float(r['profile_u_mm']),float(r['profile_v_mm'])] for r in data]);normal=(prior-pitch)/1.5;phi=np.array([float(r['cam_angle_rad']) for r in data]);rv=np.array([float(r['retraction_mm']) for r in data])/1000;F=P['preload_N']+P['slope_N_m']*rv;theta=P['initial_spring_angle_rad']+phi;phip=F/(1000*P['spring_k_Nm_rad']*theta);rho=15-rv*1000
v=np.c_[-np.cos(phi)-rho*np.sin(phi)*phip,-np.sin(phi)+rho*np.cos(phi)*phip]
oldJ=next(x['axis_y_inertia_kg_m2'] for x in I['rotating_parts'] if x['name']=='01_working_cam');restJ=I['cam_axis_inertia_kg_m2']-oldJ;oldroller=next(x['mass_kg'] for x in I['plunger_parts'] if x['name']=='13_roller');restmp=I['physical_plunger_mass_kg']-oldroller
O=R/'rotor_sizing';O.mkdir(exist_ok=True);rows=[]
for rr in [1.,1.5,2.,2.5,3.]:
 profile=pitch+rr*normal;edge=cq.Edge.makeSpline([cq.Vector(x,y,0) for x,y in profile]);aa=np.linspace(math.atan2(profile[-1,1],profile[-1,0]),math.atan2(profile[0,1],profile[0,0]),50);arc=[cq.Vector(3.5*math.cos(a),3.5*math.sin(a),0) for a in aa]
 wire=cq.Wire.assembleEdges([edge,cq.Edge.makeLine(edge.endPoint(),arc[0]),cq.Edge.makeSpline(arc),cq.Edge.makeLine(arc[-1],edge.startPoint())]);solid=cq.Solid.extrudeLinear(wire,[],cq.Vector(0,0,3))
 sh=cq.Workplane().add(solid).union(cq.Workplane('XY').circle(4.1).extrude(3)).val().rotate((0,0,0),(0,0,1),-90).rotate((0,0,0),(1,0,0),90).translate((0,1.5,36))
 bore=cq.Solid.makeCylinder(1.55,10,cq.Vector(0,-2,36),cq.Vector(0,1,0));flat=cq.Workplane('XY').box(4,11,7).translate((3.30,3,36)).val();sh=sh.cut(bore.cut(flat));assert sh.isValid()
 mass=sh.Volume()*.00785/1000;cm=np.array(sh.Center().toTuple())*.001;Ic=np.array(cq.Shape.matrixOfInertia(sh))*.00785*1e-9;Jcam=Ic[1,1]+mass*(cm[0]**2+(cm[2]-.036)**2);J=Jcam+restJ
 mp=restmp+math.pi*(rr**2-.6**2)*3*.00785/1000;meq=J*(phip*1000)**2
 co=np.cos(phi);si=np.sin(phi);lx=profile[:,1];lz=-profile[:,0];wx=co*lx+si*lz;wz=-si*lx+co*lz;tx=v[:,1];tz=-v[:,0];twx=co*tx+si*tz;twz=-si*tx+co*tz;nn=np.sqrt(twx**2+twz**2);twx/=nn;twz/=nn;lam=(phip*wz)*twx+(-phip*wx-1)*twz
 gap=3-rr
 rows.append(dict(roller_radius_mm=rr,cam_mass_g=mass*1000,cam_axis_inertia_kg_m2=J,plunger_mass_g=mp*1000,reflected_max_g=float(max(meq)*1000),plunger_plus_reflected_max_g=float((mp+max(meq))*1000),roller_torque_coefficient_max_per_mm=float(max(abs(lam)/rr)),crosshead_nominal_gap_mm=gap,clearance_criterion_pass=gap>=.5))
 cq.exporters.export(sh,str(O/f'cam_roller_R{rr:.1f}.step'))
with (O/'candidates.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
best=min((r for r in rows if r['clearance_criterion_pass']),key=lambda r:r['plunger_plus_reflected_max_g']);(O/'summary.json').write_text(json.dumps(dict(candidates=rows,selected=best,scope='CAM+roller sizing with fixed housing and target force law; no independent manufacturing, contact strength or full assembly validation'),indent=2));print(json.dumps(best,indent=2),flush=True)

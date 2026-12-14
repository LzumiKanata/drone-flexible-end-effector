"""Nominal CAD-derived rigid-body kinetic metric in SI units.
Small-coordinate q=[base_z,carrier_z,ux,uy,psi_x,psi_y,probe_z].
Angular psi is chosen so a plane's local normal displacement is x*psi_x+y*psi_y.
Coils are excluded from rigid bodies and separately reported, not treated as rigid moving lumps.
"""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
import cadquery as cq
CAD=R.parent/'final40/cad';OUT=R/'mass_properties';OUT.mkdir(exist_ok=True)
rows=json.loads((CAD/'bom.json').read_text());bodies=[];coils=[]
for row in rows:
 if 'coil' in row['name']:coils.append(row);continue
 if row['module']=='fixed':continue # base equivalent mass already includes the fixed attachment; avoid double-counting.
 sh=cq.importers.importStep(str(CAD/'parts'/(row['name']+'.step'))).val();volume=sh.Volume();density_g_mm3=row['geometric_mass_g']/volume
 cen=np.array(sh.Center().toTuple())*.001;inertia=np.array(cq.Shape.matrixOfInertia(sh))*density_g_mm3*1e-9
 assert np.linalg.eigvalsh(inertia).min()>0
 bodies.append(dict(name=row['name'],module=row['module'],mass_kg=row['geometric_mass_g']/1000,center_m=cen.tolist(),centroid_inertia_kg_m2=inertia.tolist()))
(OUT/'rigid_bodies.json').write_text(json.dumps(bodies,indent=2))
def rx(t):return np.array([[1,0,0],[0,np.cos(t),-np.sin(t)],[0,np.sin(t),np.cos(t)]])
def ry(t):return np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]])
def pose(b,q):
 c=np.array(b['center_m']);mod=b['module'];rot=np.eye(3);pivot=np.array([0.,0.,.025])
 trans=np.array([0.,0.,q[1]])
 if mod in ['x_carriage','y_carriage','tilt_x','tilt_xy','probe_carriage']:trans[0]=q[2]
 if mod in ['y_carriage','tilt_x','tilt_xy','probe_carriage']:trans[1]=q[3]
 if mod=='tilt_x':rot=rx(q[5])
 if mod in ['tilt_xy','probe_carriage']:rot=rx(q[5])@ry(-q[4])
 # Relative probe prismatic joint follows the tilted local axis.
 if mod=='probe_carriage':c=c+np.array([0,0,q[6]-q[1]])
 return pivot+rot@(c-pivot)+trans,rot

def jac(b,q,h=1e-7):
 pos,rot=pose(b,q);jv=np.zeros((3,7));jw=np.zeros((3,7))
 for i in range(7):
  dq=np.zeros(7);dq[i]=h;pa,ra=pose(b,q+dq);pb,rb=pose(b,q-dq)
  jv[:,i]=(pa-pb)/(2*h);omega=(ra-rb)/(2*h)@rot.T;jw[:,i]=[omega[2,1],omega[0,2],omega[1,0]]
 return jv,jw,rot

def massmatrix(q,h=1e-7):
 m=np.zeros((7,7));m[0,0]=.8
 for b in bodies:
  jv,jw,rot=jac(b,q,h);I=rot@np.array(b['centroid_inertia_kg_m2'])@rot.T
  m+=b['mass_kg']*jv.T@jv+jw.T@I@jw
 return m
q=np.zeros(7);m=massmatrix(q);m2=massmatrix(q,h=5e-8)
# Independent direct finite motion energy versus Jacobian-based quadratic form.
rng=np.random.default_rng(20261208);errors=[]
for _ in range(24):
 vel=rng.normal(size=7)*np.array([.1,.1,.05,.05,.3,.3,.1]);dt=1e-7;E=.5*.8*vel[0]**2
 for b in bodies:
  p0,r0=pose(b,q);pa,ra=pose(b,q+vel*dt);pb,rb=pose(b,q-vel*dt);v=(pa-pb)/(2*dt);om=(ra-rb)/(2*dt)@r0.T;omega=np.array([om[2,1],om[0,2],om[1,0]])
  E+=.5*b['mass_kg']*(v@v)+.5*omega@(r0@np.array(b['centroid_inertia_kg_m2'])@r0.T)@omega
 errors.append(abs(E-.5*vel@m@vel)/max(E,1e-30))
assert max(errors)<1e-6;assert np.linalg.eigvalsh(m).min()>0;assert np.max(abs(m-m.T))<1e-12
qtilt=q.copy();qtilt[4:6]=np.deg2rad([8.485,8.485]);mt=massmatrix(qtilt)
summary=dict(coordinates=['base_z','carrier_z','ux','uy','psi_x','psi_y','probe_z'],base_equivalent_mass_kg=.8,base_mass_definition='Includes rigid mount; fixed tool mass not added again',rigid_body_count=len(bodies),rigid_body_mass_kg=sum(b['mass_kg'] for b in bodies),excluded_spring_mass_kg=sum(b['geometric_mass_g'] for b in coils)/1000,nominal_mass_matrix=m.tolist(),combined_tilt_mass_matrix=mt.tolist(),nominal_diagonal=np.diag(m).tolist(),finite_difference_step_matrix_abs_error=float(np.max(abs(m-m2))),direct_kinetic_energy_max_relative_error=max(errors),limitations=['Material densities and purchased-component geometry remain assumptions, not measured masses','Coil effective mass and coil deformation are excluded; reported separately','This extracts kinematics and inertia only. Coriolis, force Jacobians, stop and contact geometry must be updated consistently before dynamic integration','Probe joint is along its tilted local axis; previous global probe coordinate was only a small-angle approximation'])
(OUT/'mass_matrix_audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
np.savetxt(OUT/'mass_matrix_nominal.csv',m,delimiter=',',header=','.join(summary['coordinates']),comments='')
print(json.dumps({k:v for k,v in summary.items() if 'matrix' not in k or isinstance(v,(int,float))},ensure_ascii=False,indent=2),flush=True)

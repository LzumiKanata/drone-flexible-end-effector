"""CAD virtual-work gravity audit; conditional static certificate, not flight validation."""
from pathlib import Path
import sys,json,csv,hashlib
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
from scipy.optimize import linprog
O=R/'gravity';O.mkdir(exist_ok=True)
bodies=json.loads((R/'mass_properties/rigid_bodies.json').read_text())
G=9.80665
def rx(a):
 c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):
 c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
EX=np.array([[0,0,0],[0,0,-1],[0,1,0]])
EY=np.array([[0,0,1],[0,0,0],[-1,0,0]])
def pose_jac(b,q):
 c=np.array(b['center_m']);mod=b['module'];pivot=np.array([0,0,.025]);rot=np.eye(3)
 t=np.array([0.,0.,q[1]]);j=np.zeros((3,7));j[2,1]=1
 if mod in ['x_carriage','y_carriage','tilt_x','tilt_xy','probe_carriage']:t[0]=q[2];j[0,2]=1
 if mod in ['y_carriage','tilt_x','tilt_xy','probe_carriage']:t[1]=q[3];j[1,3]=1
 if mod=='tilt_x':rot=rx(q[5])
 if mod in ['tilt_xy','probe_carriage']:rot=rx(q[5])@ry(-q[4])
 if mod=='probe_carriage':
  c=c+np.array([0,0,q[6]-q[1]])
  j[:,1]-=rot[:,2];j[:,6]=rot[:,2]
 if mod=='tilt_x':j[:,5]=EX@rot@(c-pivot)
 if mod in ['tilt_xy','probe_carriage']:
  j[:,4]=rx(q[5])@(-EY)@ry(-q[4])@(c-pivot)
  j[:,5]=EX@rot@(c-pivot)
 return pivot+rot@(c-pivot)+t,j
def potential(q,g):return -sum(b['mass_kg']*(g@pose_jac(b,q)[0]) for b in bodies)
def force(q,g):return sum((pose_jac(b,q)[1].T@(b['mass_kg']*g) for b in bodies),start=np.zeros(7))
def write_csv(name,rows):
 with (O/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Independent potential finite differences at randomly selected finite poses.
rng=np.random.default_rng(20261210);checks=[]
for i in range(128):
 q=np.zeros(7);q[1]=rng.uniform(0,.012);q[2:4]=rng.uniform(-.003,.003,2)
 q[4:6]=rng.uniform(-np.deg2rad(12),np.deg2rad(12),2);q[6]=q[1]-rng.uniform(0,.004)
 g=rng.normal(size=3);g*=G/np.linalg.norm(g);a=force(q,g)
 for h in [1e-6,5e-7]:
  fd=np.array([-(potential(q+np.eye(7)[j]*h,g)-potential(q-np.eye(7)[j]*h,g))/(2*h) for j in range(7)])
  checks.append(dict(id=i,step=h,max_force_abs_error_N=float(np.max(abs(fd[[0,1,2,3,6]]-a[[0,1,2,3,6]]))),max_torque_abs_error_Nm=float(np.max(abs(fd[4:6]-a[4:6])))))
assert max(x['max_force_abs_error_N'] for x in checks)<1e-8
assert max(x['max_torque_abs_error_Nm'] for x in checks)<1e-8
write_csv('potential_virtual_work_checks.csv',checks)
axes={axis:force(np.zeros(7),np.eye(3)[i]*G).tolist() for i,axis in enumerate(['x','y','z'])}
wx,wy=axes['x'][2],axes['y'][3]
Fmin=json.loads((R.parent/'research_v3/results/summary.json').read_text())['normal_bounds'][0]
Qmax=1.2;mu=.35;mup=.1;D=.6;fg=.1;delta=.002;err=.003;tau=.1
cap=mu*(Fmin-Qmax)+mup*Qmax
kt=json.loads((R.parent/'research_v3/results/designs.json').read_text())['Q']['kt']
a=err*(1+tau)/(delta*(1-tau))
gcrit=(cap-fg-a*(D+fg))/(1+a)
kcrit=(D+fg+gcrit)/(delta*(1-tau))
gfixed=min(kt*delta*(1-tau)-D-fg,cap-fg-kt*err*(1+tau))
rows=[]
for deg in np.linspace(0,360,361):
 roll=np.deg2rad(deg);gv=np.array([G*np.cos(roll),G*np.sin(roll),0.])
 f=force(np.zeros(7),gv);w=float(np.linalg.norm(f[2:4]))
 lo=(D+fg+w)/(delta*(1-tau));hi=(cap-fg-w)/(err*(1+tau))
 rows.append(dict(roll_deg=float(deg),gravity_ux_N=float(f[2]),gravity_uy_N=float(f[3]),gravity_norm_N=w,gravity_psi_x_Nm=float(f[4]),gravity_psi_y_Nm=float(f[5]),lower_N_m=lo,upper_N_m=hi,certificate_nonempty=hi>=lo))
write_csv('wall_roll_boundary.csv',rows)
band=[]
for w in np.linspace(0,.9,181):
 lo=(D+fg+w)/(delta*(1-tau));hi=(cap-fg-w)/(err*(1+tau))
 # Independent LP of the two original affine inequalities.
 lp=linprog([0.],A_ub=[[-delta*(1-tau)],[err*(1+tau)]],b_ub=[-(D+fg+w),cap-fg-w],bounds=[(0,None)],method='highs')
 assert bool(lp.success)==bool(hi>=lo)
 band.append(dict(residual_gravity_N=float(w),lower_N_m=lo,upper_N_m=hi,lp_feasible=bool(lp.success)))
write_csv('residual_gravity_band.csv',band)
summary=dict(source_rigid_bodies_sha256=hashlib.sha256((R/'mass_properties/rigid_bodies.json').read_bytes()).hexdigest(),seed=20261210,gravity_m_s2=G,rigid_body_count=len(bodies),nominal_generalized_gravity_positive_axis=axes,nominal_axis_loads_N=dict(x=wx,y=wy),normal_force_lower_N=Fmin,probe_force_upper_N=Qmax,conservative_friction_capacity_N=cap,existing_kt_N_m=kt,maximum_residual_gravity_for_reoptimized_band_N=gcrit,kt_at_band_closure_N_m=kcrit,maximum_residual_gravity_for_existing_kt_N=gfixed,minimum_compensation_fraction_reoptimized=dict(x=1-gcrit/wx,y=1-gcrit/wy),minimum_compensation_fraction_existing_kt=dict(x=1-gfixed/wx,y=1-gfixed/wy),nominal_feedforward_target_offset_m=dict(x=-wx/kt,y=-wy/kt),virtual_work_max_force_error_N=max(x['max_force_abs_error_N'] for x in checks),virtual_work_max_torque_error_Nm=max(x['max_torque_abs_error_Nm'] for x in checks),lp_checks=len(band),assumptions=dict(friction_coefficients=[mu,mup],free_disturbance_N=D,guide_friction_bound_N=fg,free_deflection_allow_m=delta,wall_target_error_m=err,stiffness_tolerance=tau),meaning='Extension of the previous two-load-case sufficient stiffness certificate: free drift under gravity+disturbance; wall hold under target error+gravity. Triangle-inequality worst directions; does not prove physical impossibility when certificate is empty.',limitations=['Nominal V4 linear cartridge rigid-body geometry; excludes coils/cables/couplant and enlarged candidate C','Wall roll is varied at zero relative tilt; potential check at finite tilt validates gravity mapping only, not full finite-pose dynamics','The free-load disturbance is not also added in the wall-hold load case; simultaneous disturbance needs a stricter budget','Gravity norm is generalized joint loading, not all moving mass times g at the wall','Translation band omits pad moment distribution; gravity torques are reported separately, not certified','Compensation is a hypothetical upstream spring target bias or mechanical counterbalance; joint position, attitude and real stiffness must be measured','No flight model or real sensor safety conclusion'])
(O/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))

from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from coupled import *
from scipy.integrate import solve_ivp
O=R/'results';d=json.loads((O/'plateau_design.json').read_text());kn=d['kn'];pre=d['preload'];kt=d['kt'];ks=A['stop_k'];xf=-pre/(ks+kn);h=A['pivot_height'];mass=np.array([.8,.068,.068,.068,.08*.00019,.08*.00019,.012])
def Uq(r):return .98*.00025*(np.logaddexp(r/.00025,-r/.00025)-np.log(2))+.5*20*r*r
def energy(y):
 q,v=y[:7],y[7:];x=q[0]-q[1]+xf;r=q[1]+d['gap']-q[6];delta=q[1]+POS@q[4:6]
 return float(.5*np.sum(mass*v*v)+.5*A['base_k']*q[0]**2+.5*kt*(q[2:4]@q[2:4])+.5*A['tilt_k']*(q[4:6]@q[4:6])+pre*x+.5*kn*x*x+.5*ks*(min(x,0)**2+max(x-.012,0)**2)+Uq(r)+.5*ks*(min(r,0)**2+max(r-.005,0)**2)+.5*A['pad_k']*(np.maximum(delta,0)@np.maximum(delta,0))+.5*A['probe_contact_k']*max(q[6],0)**2)
def rhs(t,y):
 q,v=y[:7],y[7:];x=q[0]-q[1]+xf;r=q[1]+d['gap']-q[6]
 fs=pre+kn*x+d['cn']*(v[0]-v[1])+ks*min(x,0)+ks*max(x-.012,0)
 fq=.98*np.tanh(r/.00025)+20*r+A['probe_c']*(v[1]-v[6])+ks*min(r,0)+ks*max(r-.005,0)
 delta=q[1]+POS@q[4:6];dv=v[1]+POS@v[4:6];ff=np.where(delta>=0,np.maximum(0,A['pad_k']*delta+A['pad_c']*dv),0)
 fp=max(0,A['probe_contact_k']*q[6]+A['probe_contact_c']*v[6]) if q[6]>=0 else 0.
 vt=v[2:4]+h*v[4:6];sn=np.linalg.norm(vt);wall=-(.35*ff.sum()+.1*fp)*np.tanh(sn/A['veps'])*vt/max(sn,1e-16)
 guide=-A['guide_friction']*v[2:4]/np.sqrt(v[2:4]@v[2:4]+A['veps']**2)
 force=np.r_[-A['base_k']*q[0]-A['base_c']*v[0]-fs,fs-ff.sum()-fq,-kt*q[2:4]-A['lateral_c']*v[2:4]+guide+wall,-A['tilt_k']*q[4:6]-A['tilt_c']*v[4:6]-POS.T@ff+h*wall,fq-fp]
 return np.r_[v,force/mass]
y=np.zeros(14);y[1]=.0002;y[2]=.0005;y[4:6]=[.015,-.01];y[6]=.00003
t=np.linspace(0,.5,2501);sol=solve_ivp(rhs,(0,.5),y,method='Radau',rtol=1e-9,atol=1e-12,max_step=.0005,t_eval=t);assert sol.success
E=np.array([energy(z) for z in sol.y.T]);np.savez_compressed(O/'energy_release.npz',time=t,energy=E,state=sol.y)
report=dict(max_step_increase_J=float(np.diff(E).max()),initial_energy_J=float(E[0]),final_energy_J=float(E[-1]),solver=sol.message)
assert np.diff(E).max()<1e-8,report
(O/'energy_check.json').write_text(json.dumps(report,indent=2));print(report)

"""Conditional seven-DOF mechanical model; SI units, no flight dynamics.
q = [base z, carrier z, carrier u_x, u_y, tilt gradient x, y, probe z].
Contact Jacobians are used consistently for forces and power.
"""
from pathlib import Path
import sys,itertools,json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
from scipy.integrate import solve_ivp
CAD_M=np.array([[0.8, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [0.0, 0.1733215892039169, 0.0, 0.0, -1.9520217380054735e-10, 6.063220707628288e-10, 0.0], [0.0, 0.0, 0.08441965681000548, 0.0, 7.341175753703265e-05, 0.0, 0.0], [0.0, 0.0, 0.0, 0.04540900437912003, 0.0, 7.341170651246616e-05, 0.0], [0.0, -1.952021738003356e-10, 7.341175753703265e-05, 0.0, 2.194267780697584e-06, -2.4849036016859747e-21, 0.0], [0.0, 6.063220707628288e-10, 0.0, 7.341170651246616e-05, -2.4782861567855504e-21, 2.818202624208187e-06, 0.0], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0028450586973467213]])
CAD_MASS=0.17616664789277306


A=dict(base_k=2500.,base_c=80.,stop_k=150000.,stroke=.012,
       pad_radius=.020,pivot_height=.013,pad_k=6000.,pad_c=2.,
       probe_contact_k=30000.,probe_contact_c=4.,probe_c=.35,
       probe_stroke=.005,tilt_k=.06,tilt_c=.003,lateral_c=2.,
       guide_friction=.10,mu_foot=.35,mu_probe=.10,veps=.0002,
       disturbance=.60,drift_allow=.002,error_allow=.003,kt_tol=.10,
       probe_window=[.8,1.2],total_window=[3.,8.],peak_limit=20.,seed=20261206)
phi=np.arange(3)*2*np.pi/3
POS=A['pad_radius']*np.c_[np.cos(phi),np.sin(phi)]

def normal_corners(k,f):
 vals=[]
 for tk,tf,d,kc in itertools.product([.9,1.1],[.95,1.05],[.003,.007],[18000.,60000.]):
  kk=k*tk;vals.append((f*tf*A['stop_k']/(A['stop_k']+kk)+kk*d)/(1+kk/A['base_k']+kk/kc))
 return min(vals),max(vals)

def kt_band(fmin,probe_max=1.2,mu_f=.35,mu_p=.1,fg=.1,error=.003):
 lo=(A['disturbance']+fg)/(A['drift_allow']*(1-A['kt_tol']))
 hi=(mu_f*(fmin-probe_max)+mu_p*probe_max-fg)/(error*(1+A['kt_tol']))
 return lo,hi

def probe_bounds(kq,fmin,fmax,gap_tol=.0001):
 # Series probe-to-wall equivalent stiffness and uncertain pad stiffness.
 lower=-np.inf;upper=np.inf
 for tq,tf,kc in itertools.product([.9,1.1],[.8,1.2],[18000.,60000.]):
  ke=1/(1/(kq*tq)+1/kc);kf=3*A['pad_k']*tf;ratio=ke/(kf+ke)
  lower=max(lower,(A['probe_window'][0]/ratio-fmin)/kf+gap_tol)
  upper=min(upper,(A['probe_window'][1]/ratio-fmax)/kf-gap_tol)
 return lower,upper

def active_equilibrium(force,kq,gap,alpha=(0.,0.),ft=(0.,0.),heights=None,padks=None):
 """Exact linear complementarity enumeration (4 unilateral contacts, 16 masks)."""
 heights=np.zeros(3) if heights is None else np.asarray(heights)
 padks=np.full(3,A['pad_k']) if padks is None else np.asarray(padks)
 ke=1/(1/kq+1/A['probe_contact_k'])
 B=np.vstack([np.c_[np.ones(3),POS],[1.,0.,0.]])
 K=np.r_[padks,ke];g=np.r_[-heights,gap]
 target=np.r_[force,A['tilt_k']*np.asarray(alpha)+A['pivot_height']*np.asarray(ft)]
 for bits in itertools.product([False,True],repeat=4):
  mask=np.array(bits);km=K*mask;H=B.T@(km[:,None]*B)+np.diag([0,A['tilt_k'],A['tilt_k']])
  if np.linalg.det(H)<1e-16:continue
  x=np.linalg.solve(H,target-B.T@(km*g));delta=B@x+g
  if np.all(delta[mask]>=-1e-10) and np.all(delta[~mask]<=1e-10):
   loads=K*np.maximum(delta,0.)
   return x,loads,mask
 raise RuntimeError('No admissible unilateral equilibrium')

def command(t,start,end,v):
 dec=.012;d=end-start;ts=max(0.,d/v-dec/2)
 if t<ts:return start+v*t,v
 if t<ts+dec:
  u=t-ts;return start+v*ts+v/2*(u+dec/np.pi*np.sin(np.pi*u/dec)),v/2*(1+np.cos(np.pi*u/dec))
 return end,0.

def simulate(design,env=None,trace=False,method='LSODA',rtol=3e-7,step=.0008):
 e=dict(mass=.8,tip_mass=0.17616664789277306,v=.12,d=.005,angle_deg=6.,azimuth=0.,error=.003,
        pad_factor=1.,k_factor=1.,pre_factor=1.,probe_factor=1.,gap_error=0.,
        mu_foot=.35,mu_probe=.10,roughness=[0.,0.,0.],veps=A['veps'])
 if env:e.update(env)
 kn=design['kn']*e['k_factor'];pre=design['preload']*e['pre_factor'];cn=design['cn']
 kt=design['kt']*e['k_factor'];kq=design['kq']*e['probe_factor'];gap=design['gap']+e['gap_error']
 alpha=np.deg2rad(e['angle_deg'])*np.array([np.cos(e['azimuth']),np.sin(e['azimuth'])])
 heights=np.asarray(e['roughness']);ks=A['stop_k'];xf=-pre/(ks+kn);kp=A['pad_k']*e['pad_factor']
 M=e['mass'];mp=.15*e['tip_mass'];mc=.85*e['tip_mass'];J=e['tip_mass']*.00019
 free_q=-design.get('probe_preload',0.)*e['probe_factor']/(ks+kq)
 gap=gap+free_q
 q0=np.zeros(7);q0[1]=-max(float((POS@alpha-heights).max()),gap-free_q);q0[0]=q0[1];q0[4:6]=alpha;q0[6]=q0[1]+gap-free_q
 v0=np.zeros(7);v0[[0,1,6]]=e['v'];start=q0[0]
 mass_matrix=CAD_M.copy();mass_matrix[0,0]=M;mass_matrix[1:,1:]*=e['tip_mass']/CAD_MASS;
 invmass=np.linalg.inv(mass_matrix);ed=e['error']*np.array([np.cos(e['azimuth']),np.sin(e['azimuth'])])
 def forces(t,q,v):
  x=q[0]-q[1]+xf;dv=v[0]-v[1]
  fs=pre+kn*x+cn*dv+ks*min(x,0.)+ks*max(x-A['stroke'],0.)
  re=q[1]+gap-q[6];rv=v[1]-v[6]
  elastic_q=(design.get('plateau_force',.98)*e['probe_factor']*np.tanh(re/.00025)+20*re) if design.get('probe_law')=='plateau' else kq*re
  if design.get('probe_law')=='preloaded':elastic_q=design['probe_preload']*e['probe_factor']+design['kq']*e['probe_factor']*re
  fq=elastic_q+A['probe_c']*rv+design.get('probe_dry_friction',0.)*np.tanh(rv/.00002)+ks*min(re,0.)+ks*max(re-free_q-A['probe_stroke'],0.)
  delta=q[1]+POS@q[4:6]-heights;deldot=v[1]+POS@v[4:6]
  fn=np.where(delta>=0,np.maximum(0,kp*delta+A['pad_c']*deldot),0.)
  fp=max(0,A['probe_contact_k']*q[6]+A['probe_contact_c']*v[6]) if q[6]>=0 else 0.
  # Smooth Coulomb law: power <= 0; finite micro-creep is expected.
  vt=v[2:4]+A['pivot_height']*v[4:6];speed=np.linalg.norm(vt)
  cap=e['mu_foot']*fn.sum()+e['mu_probe']*fp
  wallfoot=-e['mu_foot']*fn.sum()*np.tanh(speed/e['veps'])*vt/max(speed,1e-16)
  hprobe=.01552199860185707
  vtp=v[2:4]+hprobe*v[4:6];sp=np.linalg.norm(vtp)
  wallprobe=-e['mu_probe']*fp*np.tanh(sp/e['veps'])*vtp/max(sp,1e-16)
  wall=wallfoot+wallprobe
  tt=.08;s=min(1.,t/tt);target=ed*(.5-.5*np.cos(np.pi*s));td=ed*(.5*np.pi/tt*np.sin(np.pi*s)) if t<tt else np.zeros(2)
  relvel=td-v[2:4];guide=A['guide_friction']*relvel/np.sqrt(relvel@relvel+e['veps']**2)
  lat=kt*(target-q[2:4])+A['lateral_c']*relvel+guide
  cmd,vcmd=command(t,start,e['d'],e['v']);drive=A['base_k']*(cmd-q[0])+A['base_c']*(vcmd-v[0])
  Q=np.r_[drive-fs,fs-fn.sum()-fq,lat+wall,
          A['tilt_k']*(alpha-q[4:6])-A['tilt_c']*v[4:6]-POS.T@fn+A['pivot_height']*wallfoot+hprobe*wallprobe,
          fq-fp]
  return Q,fn,fp,x-xf,re-free_q,wall,cap,vt
 def rhs(t,y):
  q,v=y[:7],y[7:];Q,*_=forces(t,q,v)
  jc=design.get('cam_inertia',0.)
  if not jc:return np.r_[v,invmass@Q]
  re=q[1]+gap-q[6];rv=v[1]-v[6]
  force_nom=.956+20*re;ktheta=.003
  theta2=.6**2+2*(.956*re+10*re*re)/ktheta
  if theta2<=0:raise ValueError('Outside cam energy relation domain')
  theta=np.sqrt(theta2);dphi=force_nom/(ktheta*theta);ddphi=20/(ktheta*theta)-force_nom*dphi/(ktheta*theta**2)
  b=np.array([0.,dphi,0.,0.,-1.,0.,-dphi])
  convective=jc*b*ddphi*rv**2
  arhs=invmass@(Q-convective);invb=invmass@b
  acc=arhs-jc*invb*(b@arhs)/(1+jc*(b@invb))
  return np.r_[v,acc]
 times=np.linspace(0,.8,2001);sol=solve_ivp(rhs,(0,.8),np.r_[q0,v0],method=method,rtol=rtol,atol=rtol*1e-4,max_step=step,t_eval=times)
 if not sol.success:raise RuntimeError(sol.message)
 vals=[forces(t,q,v) for t,q,v in zip(times,sol.y[:7].T,sol.y[7:].T)]
 pads=np.array([z[1] for z in vals]);probe=np.array([z[2] for z in vals]);total=pads.sum(axis=1)+probe
 residual=np.linalg.norm(sol.y[4:6].T,axis=1)*180/np.pi;tail=times>=.65
 contact=sol.y[2:4].T+A['pivot_height']*(sol.y[4:6].T-alpha)
 full=np.all(pads>.05,axis=1);loaded=full&(probe>=.8)&(probe<=1.2)&(residual<=1.)
 good=loaded&(total>=3)&(total<=8);bad=np.where(~good)[0];settle=times[bad[-1]+1] if len(bad) and bad[-1]+1<len(times) else (0. if not len(bad) else None)
 cap=np.array([z[6] for z in vals]);demand=kt*e['error']+A['guide_friction'];margin=cap[tail].min()-demand
 m=dict(total_peak=float(total.max()),total_steady=float(total[tail].mean()),probe_peak=float(probe.max()),probe_steady=float(probe[tail].mean()),
        min_pad_steady=float(pads[tail].min()),residual_deg=float(residual[tail].max()),settle=settle,
        max_normal_stroke_mm=float(max(z[3] for z in vals)*1000),max_probe_retraction_mm=float(max(z[4] for z in vals)*1000),
        contact_shift_mm=float(np.linalg.norm(contact[-1])*1000),late_creep_mm=float(np.linalg.norm(contact[-1]-contact[np.searchsorted(times,.4)])*1000),
        static_friction_margin=float(margin),full_contact_tail=bool(np.all(full[tail])),
        success=bool(np.all(good[tail]) and total.max()<=20 and max(z[3] for z in vals)<=.012 and max(z[4] for z in vals)<=.005 and margin>=0))
 if trace:return m,dict(time=times,q=sol.y[:7],v=sol.y[7:],pad_force=pads,probe_force=probe,total_force=total,residual_deg=residual,contact_shift=contact,friction_cap=cap)
 return m

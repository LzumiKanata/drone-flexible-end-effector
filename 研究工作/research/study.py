"""Bridge-contact end-effector: independent, conditional numerical pre-study.
SI units. No experimental or flight data. See assumptions.json and README.
"""
from pathlib import Path
import sys, json, csv, itertools, time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'python_deps'))
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
A=dict(base_mass=.8,tip_mass=.08,base_k=2500.,base_c=80.,contact_k=30000.,contact_c=8.,stroke=.012,stop_k=150000.,speed=.12,overtravel=.005,duration=.6,force_window=[3.,8.],speed_range=[.04,.20],overtravel_range=[.003,.007],contact_k_range=[18000.,60000.],friction_min=.35,lateral_error=.003,disturbance=.6,guide_friction_budget=.1,free_drift_limit=.002,stiffness_tolerance=.10,preload_tolerance=.05,pad_radius=.020,pivot_to_pad=.013,pivot_eccentricity=.001,tilt_max_deg=12.,residual_tilt_limit_deg=1.)
(OUT/'assumptions.json').write_text(json.dumps(A,indent=2))
def static_force(k,f,d,kc):
 # Include finite extension-stop deflection in the free/preloaded reference.
 return (f*A['stop_k']/(A['stop_k']+k)+k*d)/(1+k/A['base_k']+k/kc)
def corners(k,f):
 vals=[static_force(k*tk,f*tf,d,kc) for tk,tf,d,kc in itertools.product([.9,1.1],[.95,1.05],A['overtravel_range'],A['contact_k_range'])]
 return min(vals),max(vals)
def command(t,d,v):
 dec=.01;ts=max(0.,d/v-dec/2)
 if t<ts:return v*t,v
 if t<ts+dec:
  u=t-ts;return v*ts+v/2*(u+dec/np.pi*np.sin(np.pi*u/dec)),v/2*(1+np.cos(np.pi*u/dec))
 return d,0.
def simulate(k,c,f,*,mass=.8,tip=.08,kc=30000.,cc=8.,v=.12,d=.005,rtol=2e-7,step=.001,method='LSODA',trace=False):
 ks=A['stop_k'];xfree=-f/(ks+k);sm=A['stroke']
 def rhs(t,y):
  xb,vb,xt,vt=y;x=xb-xt+xfree;dv=vb-vt
  fs=f+k*x+c*dv+ks*min(x,0.)+ks*max(x-sm,0.)
  fn=max(0.,kc*xt+cc*vt) if xt>=0 else 0.
  cmd,vcmd=command(t,d,v);u=A['base_k']*(cmd-xb)+A['base_c']*(vcmd-vb)
  return [vb,(u-fs)/mass,vt,(fs-fn)/tip]
 t=np.linspace(0,A['duration'],3001)
 sol=solve_ivp(rhs,(0,A['duration']),[0.,v,0.,v],method=method,rtol=rtol,atol=rtol*1e-3,max_step=step,t_eval=t)
 if not sol.success or len(sol.t)!=len(t):raise RuntimeError(sol.message)
 xb,vb,xt,vt=sol.y;x=xb-xt+xfree
 fn=np.where(xt>=0,np.maximum(0,kc*xt+cc*vt),0.)
 steady=float(fn[-251:].mean());outside=np.flatnonzero(np.abs(fn-steady)>.05*max(steady,1e-9));settle=float(t[outside[-1]+1]) if outside.size and outside[-1]+1<len(t) else (0. if not outside.size else None)
 m=dict(peak=float(fn.max()),steady=steady,settle=settle,stroke=float((x-xfree).max()),recontacts=int(np.sum((fn[1:]>1e-3)&(fn[:-1]<=1e-3))),k=k,c=c,preload=f,tip_mass=tip,mass=mass,kc=kc,cc=cc,speed=v,overtravel=d,success=bool(3<=steady<=8 and fn.max()<=20 and (x-xfree).max()<=.012 and settle is not None and settle<=.3))
 if trace:return m,dict(time=t,force=fn,base=xb,tip=xt,compression=x-xfree)
 return m

def run():
 start=time.time();grid=[]
 for k,f,c in itertools.product([300.,450.,600.,800.,1100.,1500.],[0.,1.5,2.7,3.5],[1.,4.,8.,16.,28.]):
  lo,hi=corners(k,f);ktlo=(A['disturbance']+A['guide_friction_budget'])/A['free_drift_limit']/.9;kthi=(A['friction_min']*lo-A['guide_friction_budget'])/A['lateral_error']/1.1
  row=dict(k=k,preload=f,c=c,min_steady=lo,max_steady=hi,kt_low=ktlo,kt_high=kthi,feasible=bool(lo>=3 and hi<=8 and kthi>=ktlo))
  if row['feasible']:
   runs=[simulate(k,c,f),simulate(k,c,f,tip=.14,kc=60000.,v=.2,d=.007)]
   row.update(worst_peak=max(r['peak'] for r in runs),worst_settle=max((r['settle'] if r['settle'] is not None else 1) for r in runs),worst_stroke=max(r['stroke'] for r in runs))
   row['objective']=row['worst_peak']+8*row['worst_settle'];row['dynamic_feasible']=row['worst_stroke']<=.012 and row['worst_settle']<=.3 and row['worst_peak']<=20
  grid.append(row)
 feasible=[r for r in grid if r.get('dynamic_feasible')]
 if not feasible:raise RuntimeError('No feasible design in the frozen grid')
 best=min(feasible,key=lambda r:r['objective']);kt=(best['kt_low']+best['kt_high'])/2;best.update(kt=kt,tilt_k=.06)
 print('BEST',best,flush=True)
 groups={'R':(120000.,7.,0.),'S':(1500.,18.,0.),'H0':(1500.,35.,3.),'P':(best['k'],best['c'],best['preload']),'P_no_preload':(best['k'],best['c'],0.),'P_no_damper':(best['k'],0.,best['preload'])}
 nominal=[]
 for name,p in groups.items():
  met,tr=simulate(*p,trace=True);met['group']=name;nominal.append(met)
  np.savez_compressed(OUT/f'trace_{name}.npz',**tr)
 # Frozen hold-out scenarios differ from the 2 screening cases. Common random numbers.
 rng=np.random.default_rng(20261205);test=[];rows=[]
 for i in range(96):
  env=dict(mass=float(rng.uniform(.6,1.0)),tip=float(rng.uniform(.05,.15)),kc=float(rng.uniform(18000,60000)),cc=float(rng.uniform(4,12)),v=float(rng.uniform(.04,.20)),d=float(rng.uniform(.003,.007)))
  tk=float(rng.uniform(.9,1.1));tf=float(rng.uniform(.95,1.05));test.append(dict(id=i,**env,stiffness_factor=tk,preload_factor=tf))
  for name,(k,c,f) in groups.items():
   met=simulate(k*tk,c,f*tf,**env);met.update(group=name,id=i);rows.append(met)
  if i%24==0:print('holdout',i,flush=True)
 # Triangular full-contact linear solution and independent active-set checks.
 a=A['pad_radius'];phi=np.arange(3)*2*np.pi/3;R=np.c_[a*np.cos(phi),a*np.sin(phi)];B=np.c_[np.ones(3),R];errors=[]
 for i in range(200):
  F=float(rng.uniform(3,8));beta=rng.uniform(-.20,.20,2);Ft=rng.uniform(-1,1,2);e=rng.uniform(-.001,.001,2);kth=.06;kp=float(rng.uniform(6000,20000));M=kth*beta+F*e+A['pivot_to_pad']*Ft
  psi=M/(kth+1.5*kp*a*a);q0=np.r_[F/(3*kp),psi]
  # Independent piecewise equilibrium equations; full-contact branch expected here.
  def resid(q):
   fj=kp*np.maximum(0,B@q)
   return np.r_[fj.sum()-F,R.T@fj+kth*q[1:]-M]
  sol=root(resid,q0+np.array([1e-5,1e-4,-1e-4]),tol=1e-11)
  errors.append(float(np.max(np.abs(sol.x-q0))))
 # Spatial maps: require all 3 pads carrying >5% total force; friction and angle constraints.
 maps=[]
 for al in np.linspace(0,12,49):
  for er in np.linspace(0,.006,61):
   for name,ktnom,kth in [('H0',1800.,8.),('P',kt,.06)]:
    margin=1e9;ang=0.;minfrac=1.
    F=best['min_steady'] if name=='P' else corners(1500,3)[0]
    for az in np.linspace(0,2*np.pi,25)[:-1]:
     direction=np.array([np.cos(az),np.sin(az)]);Ft=(ktnom*1.1*er+A['guide_friction_budget'])*direction;M=kth*np.deg2rad(al)*direction+F*A['pivot_eccentricity']*direction+A['pivot_to_pad']*Ft
     kp=6000.;psi=M/(kth+1.5*kp*a*a);fi=F/3+kp*(R@psi)
     margin=min(margin,A['friction_min']*F-np.linalg.norm(Ft));ang=max(ang,np.linalg.norm(psi));minfrac=min(minfrac,float(fi.min()/F))
    maps.append(dict(group=name,angle_deg=al,error_mm=er*1000,friction_margin=margin,residual_deg=float(np.rad2deg(ang)),min_pad_fraction=minfrac,feasible=bool(margin>=0 and ang<=np.deg2rad(1) and minfrac>=.05)))
 # Solver refinement at nominal and challenging conditions, independent methods.
 checks=[]
 for label,env in [('nominal',{}),('stress',dict(tip=.14,kc=60000.,v=.2,d=.007))]:
  p=groups['P'];lo=simulate(*p,**env);hi=simulate(*p,**env,rtol=2e-9,step=.0002,method='Radau');checks.append(dict(case=label,peak_relative_error=abs(lo['peak']-hi['peak'])/hi['peak'],steady_relative_error=abs(lo['steady']-hi['steady'])/hi['steady'],lo=lo,hi=hi))
 # Zero-input, released/precompressed spring near nominal equilibrium: energy must not grow.
 k,c,f=groups['P'];xf=-f/(A['stop_k']+k)
 def energy(y):
  xb,vb,xt,vt=y;x=xb-xt+xf
  return .5*.8*vb*vb+.5*.08*vt*vt+.5*2500*xb*xb+f*x+.5*k*x*x+.5*A['stop_k']*min(x,0)**2+.5*A['stop_k']*max(x-.012,0)**2+.5*30000*max(xt,0)**2
 def erhs(t,y):
  xb,vb,xt,vt=y;x=xb-xt+xf;fs=f+k*x+c*(vb-vt)+A['stop_k']*min(x,0)+A['stop_k']*max(x-.012,0);fn=max(0,30000*xt+8*vt) if xt>=0 else 0
  return [vb,(-2500*xb-80*vb-fs)/.8,vt,(fs-fn)/.08]
 sol=solve_ivp(erhs,(0,.5),[.003,0,.0002,0],method='Radau',rtol=1e-9,atol=1e-12,t_eval=np.linspace(0,.5,2001));en=np.array([energy(y) for y in sol.y.T]);energy_check=dict(max_step_increase=float(np.diff(en).max()),initial=float(en[0]),final=float(en[-1]))
 def write(name,data):
  keys=list(dict.fromkeys(k for r in data for k in r))
  with (OUT/(name+'.csv')).open('w') as h:
   w=csv.DictWriter(h,fieldnames=keys);w.writeheader();w.writerows(data)
 write('design_grid',grid);write('nominal',nominal);write('holdout_scenarios',test);write('holdout_results',rows);write('contact_envelope',maps)
 summary=dict(best=best,nominal=nominal,holdout={},solver_checks=checks,active_set_max_abs_error=max(errors),energy_check=energy_check,grid_candidates=len(grid),static_feasible=sum(x['feasible'] for x in grid),dynamic_feasible=len(feasible),elapsed_s=time.time()-start)
 for name in groups:
  rr=[r for r in rows if r['group']==name];peaks=np.array([r['peak'] for r in rr]);summary['holdout'][name]=dict(n=len(rr),success=sum(r['success'] for r in rr),peak_median=float(np.median(peaks)),peak_p95=float(np.quantile(peaks,.95)),peak_max=float(peaks.max()),steady_min=min(r['steady'] for r in rr),steady_max=max(r['steady'] for r in rr))
 # Paired bootstrap of model-output differences, not empirical confidence bounds.
 p=np.array([r['peak'] for r in rows if r['group']=='P']);s=np.array([r['peak'] for r in rows if r['group']=='S']);idx=rng.integers(0,96,(10000,96));boot=(p-s)[idx].mean(axis=1);summary['paired_model_resampling']=dict(mean_difference_N=float((p-s).mean()),interval95_N=np.quantile(boot,[.025,.975]).tolist(),interpretation='Conditional resampling of simulation scenarios, not experimental uncertainty')
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':run()

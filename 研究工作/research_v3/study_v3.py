from pathlib import Path
import sys,json,csv,itertools,time
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from coupled import *
from scipy.optimize import root
O=R/'results';O.mkdir(exist_ok=True)
def write(name,rows):
 keys=list(dict.fromkeys(k for row in rows for k in row))
 with (O/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def exact_normal_bounds(k,pre,kq,gap):
 vals=[]
 for tk,tf,tp,tq,eg,rough,d,kcq in itertools.product([.9,1.1],[.95,1.05],[.8,1.2],[.9,1.1],[-.0001,.0001],[-.00008,.00008],[.003,.007],[18000.,60000.]):
  kk=k*tk;ke=1/(1/(kq*tq)+1/kcq);K=3*A['pad_k']*tp+ke
  bias=ke*(gap+eg)-3*A['pad_k']*tp*rough
  vals.append((pre*tf*A['stop_k']/(A['stop_k']+kk)+kk*d+kk*bias/K)/(1+kk/A['base_k']+kk/K))
 return min(vals),max(vals)
def run():
 start=time.time();(O/'assumptions.json').write_text(json.dumps(A,indent=2))
 old=json.loads((R.parent/'research/results/summary.json').read_text())['best']
 oldband=kt_band(old['min_steady']);critical=(A['guide_friction']+(1.1*.003)*(A['disturbance']+.1)/(.002*.9)+(.35-.1)*1.2)/.35
 grid=[]
 for kn,pre,kq in itertools.product([400.,500.,600.,700.,800.,900.],np.arange(3.5,5.51,.2),[250.,300.,350.,400.,450.,500.,600.]):
  lo,hi=normal_corners(kn,pre);lo-=.12;hi+=.12
  gl,gh=probe_bounds(kq,lo,hi)
  gap=(gl+gh)/2
  if not (gl>0 and gh>=gl and gap<.004):continue
  flo,fhi=exact_normal_bounds(kn,pre,kq,gap);tl,th=kt_band(flo)
  gl,gh=probe_bounds(kq,flo,fhi)
  ok=bool(flo>=3 and fhi<=8 and th>=tl and gh>=gl and (gh-gl)>=.00008)
  grid.append(dict(kn=kn,preload=float(pre),kq=kq,gap=gap,fmin=flo,fmax=fhi,kt_lo=tl,kt_hi=th,gap_lo=gl,gap_hi=gh,feasible=ok))
 feasible=sorted([r for r in grid if r['feasible']],key=lambda r:-(r['kt_hi']-r['kt_lo']))
 # Screen a prespecified leading 6 unique normal/probe combinations and 3 dampings.
 trials=[]
 for r in feasible[:6]:
  for cn in [2.,4.,8.]:
   d=dict(kn=r['kn'],preload=r['preload'],cn=cn,kt=(r['kt_lo']+r['kt_hi'])/2,kq=r['kq'],gap=r['gap'])
   cases=[simulate(d,dict(angle_deg=0.,error=0.)),simulate(d,dict(v=.20,d=.007,angle_deg=12.,tip_mass=.15,error=.003))]
   peak=max(x['total_peak'] for x in cases);probeerr=max(abs(x['probe_steady']-1) for x in cases)
   trials.append(dict(**d,peak=peak,probe_error=probeerr,feasible=all(x['success'] for x in cases),objective=peak+10*probeerr))
   print('screen',len(trials),round(peak,3),trials[-1]['feasible'],flush=True)
 eligible=[t for t in trials if t['feasible']]
 chosen=min(eligible or trials,key=lambda d:d['objective']);best={k:chosen[k] for k in ['kn','preload','cn','kt','kq','gap']}
 designs=dict(P0=dict(kn=800.,preload=3.5,cn=4.,kt=old['kt'],kq=best['kq'],gap=best['gap']),Q=best,
              Q_rigid_probe={**best,'kq':6000.,'gap':0.})
 (O/'designs.json').write_text(json.dumps(designs,indent=2));write('static_design_grid',grid);write('dynamic_screen',trials)
 print('FROZEN DESIGN',best,flush=True)
 nominal=[]
 for name,d in designs.items():
  m,tr=simulate(d,trace=True);nominal.append(dict(group=name,**m));np.savez_compressed(O/('trace_'+name+'.npz'),**tr)
 rng=np.random.default_rng(A['seed']);scenarios=[];results=[]
 for i in range(120):
  env=dict(mass=float(rng.uniform(.6,1)),tip_mass=float(rng.uniform(.05,.15)),v=float(rng.uniform(.04,.2)),d=float(rng.uniform(.003,.007)),angle_deg=float(rng.uniform(0,12)),azimuth=float(rng.uniform(0,2*np.pi)),error=float(rng.uniform(0,.003)),pad_factor=float(rng.uniform(.8,1.2)),k_factor=float(rng.uniform(.9,1.1)),pre_factor=float(rng.uniform(.95,1.05)),probe_factor=float(rng.uniform(.9,1.1)),gap_error=float(rng.uniform(-.0001,.0001)),mu_foot=float(rng.uniform(.35,.55)),mu_probe=float(rng.uniform(.1,.2)),roughness=rng.uniform(-.00008,.00008,3).tolist())
  scenarios.append(dict(id=i,**env))
  for g,d in designs.items():results.append(dict(id=i,group=g,**simulate(d,env)))
  if i%12==0:print('test',i,flush=True)
 write('nominal',nominal);write('holdout',results);(O/'scenarios.json').write_text(json.dumps(scenarios,indent=2))
 checks=[]
 for g,d in designs.items():
  rr=sorted([r for r in results if r['group']==g],key=lambda r:r['total_peak'])
  for row in [rr[0],rr[len(rr)//2],rr[-1]]:
   env={k:v for k,v in scenarios[row['id']].items() if k!='id'};ref=simulate(d,env,method='Radau',rtol=2e-9,step=.0002)
   checks.append(dict(group=g,id=row['id'],peak_rel_error=abs(ref['total_peak']-row['total_peak'])/ref['total_peak'],probe_force_abs_error=abs(ref['probe_steady']-row['probe_steady'])))
 write('solver_checks',checks)
 sens=[]
 for name,key,vals in [('friction','mu_foot',[.2,.25,.3,.35,.4,.5]),('roughness','roughness',[[-h,0,h] for h in [0,.00005,.0001,.0002,.0004]]),('regularization','veps',[.0001,.0002,.0004]),('probe_offset','gap_error',[-.0002,-.0001,0,.0001,.0002])]:
  for value in vals:sens.append(dict(study=name,value=json.dumps(value),**simulate(best,{key:value})))
 write('sensitivity',sens)
 # Independent root verification of the complementarity equilibrium over varied masks.
 eqchecks=[];equilibria=[]
 for i in range(240):
  F=float(rng.uniform(.3,8));alpha=rng.uniform(-.2,.2,2);ft=rng.uniform(-1,1,2);hs=rng.uniform(-.0002,.0002,3);pks=rng.uniform(4800,7200,3)
  x,loads,mask=active_equilibrium(F,best['kq'],best['gap'],alpha,ft,hs,pks);ke=1/(1/best['kq']+1/A['probe_contact_k'])
  def residual(q):
   ff=pks*np.maximum(0,q[0]+POS@q[1:]-hs);fp=ke*max(0,q[0]+best['gap'])
   return np.r_[(ff.sum()+fp-F)/18000,(A['tilt_k']*(q[1:]-alpha)+POS.T@ff-A['pivot_height']*ft)/5]
  sol=root(residual,x+np.array([1e-6,1e-5,-1e-5]),tol=1e-10)
  err=float(np.max(np.abs(sol.x-x)));eqchecks.append(err);equilibria.append(dict(id=i,total=F,probe=float(loads[3]),active=''.join(str(int(v)) for v in mask),root_error=err,root_success=bool(sol.success)))
 write('equilibrium_checks',equilibria)
 # Four-contact regime map: independent force allocation and friction condition.
 maps=[]
 for g,d in {'P0':designs['P0'],'Q':best}.items():
  F=exact_normal_bounds(d['kn'],d['preload'],d['kq'],d['gap'])[0]
  for angle,error in itertools.product(np.linspace(0,12,25),np.linspace(0,.005,51)):
   worst=1e9;minpad=1e9;angmax=0.;probe=0.
   for az in np.linspace(0,2*np.pi,24,endpoint=False):
    direction=np.array([np.cos(az),np.sin(az)]);demand=(d['kt']*1.1*error+.1)*direction
    x,ff,mask=active_equilibrium(F,d['kq'],d['gap'],np.deg2rad(angle)*direction,demand)
    cap=.35*ff[:3].sum()+.1*ff[3];worst=min(worst,cap-np.linalg.norm(demand));minpad=min(minpad,float(ff[:3].min()));angmax=max(angmax,float(np.linalg.norm(x[1:])*180/np.pi));probe=float(ff[3])
   maps.append(dict(group=g,angle_deg=angle,error_mm=error*1000,friction_margin=worst,min_pad=minpad,residual_deg=angmax,probe_force=probe,feasible=bool(worst>=0 and minpad>=.05 and angmax<=1 and .8<=probe<=1.2)))
 write('four_contact_map',maps)
 summary=dict(best=best,normal_bounds=exact_normal_bounds(best['kn'],best['preload'],best['kq'],best['gap']),old_kt_band=oldband,required_total_lower=critical,static_rows=len(grid),static_feasible=len(feasible),screen_runs=len(trials)*2,nominal=nominal,holdout={},solver_max_peak_relative_error=max(r['peak_rel_error'] for r in checks),equilibrium_max_abs_error=max(eqchecks),equilibrium_active_masks=sorted(set(x['active'] for x in equilibria)),elapsed_s=time.time()-start)
 for g in designs:
  rr=[r for r in results if r['group']==g];summary['holdout'][g]=dict(n=len(rr),success=sum(r['success'] for r in rr),peak_median=float(np.median([r['total_peak'] for r in rr])),peak_max=max(r['total_peak'] for r in rr),probe_min=min(r['probe_steady'] for r in rr),probe_max=max(r['probe_steady'] for r in rr),friction_fail=sum(r['static_friction_margin']<0 for r in rr),full_contact_fail=sum(not r['full_contact_tail'] for r in rr))
 (O/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':run()

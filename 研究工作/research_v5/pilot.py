"""Exploratory paired pilot; not independent validation or final optimisation."""
from pathlib import Path
import sys,json,csv,types,time
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
# Keep force/damping conventions of the audited baseline, explicitly change inertia and friction lever arm.
src=(R.parent/'final40/friction_model.py').read_text()
old=types.ModuleType('old_model');old.__file__=str(R.parent/'final40/friction_model.py');exec(compile(src,old.__file__,'exec'),old.__dict__)
M=np.array(json.loads((R/'mass_properties/mass_matrix_audit.json').read_text())['nominal_mass_matrix']);rigidmass=json.loads((R/'mass_properties/mass_matrix_audit.json').read_text())['rigid_body_mass_kg']
newsrc=src.replace("mass=.8,tip_mass=.08",f"mass=.8,tip_mass={rigidmass}")
newsrc=newsrc.replace("q0=np.zeros(7);q0[1]", "free_q=-design.get('probe_preload',0.)*e['probe_factor']/(ks+kq)\n gap=gap+free_q\n q0=np.zeros(7);q0[1]")
# Initial probe retraction is the free equilibrium, so preload is balanced by the extension stop.
newsrc=newsrc.replace("q0[6]=q0[1]+gap", "q0[6]=q0[1]+gap-free_q")
newsrc=newsrc.replace("q0[1]=-max(float((POS@alpha-heights).max()),gap)","q0[1]=-max(float((POS@alpha-heights).max()),gap-free_q)")
newsrc=newsrc.replace("elastic_q=(design.get('plateau_force',.98)","elastic_q=(design.get('plateau_force',.98)") # keep explicit branch below
needle="  fq=elastic_q+A['probe_c']*rv"
newsrc=newsrc.replace(needle,"  if design.get('probe_law')=='preloaded':elastic_q=design['probe_preload']*e['probe_factor']+design['kq']*e['probe_factor']*re\n  fq=elastic_q+A['probe_c']*rv")
# Constant metric is the local kinetic model at the nominal CAD pose, not a full finite-angle multibody solver.
newsrc=newsrc.replace("massvec=np.array([M,mc,mc,mc,J,J,mp]);", "mass_matrix=CAD_M.copy();mass_matrix[0,0]=M;mass_matrix[1:,1:]*=e['tip_mass']/CAD_MASS;\n invmass=np.linalg.inv(mass_matrix);")
newsrc=newsrc.replace("Q/massvec", "invmass@Q")
oldwall="wall=-cap*np.tanh(speed/e['veps'])*vt/max(speed,1e-16)"
newwall="""wallfoot=-e['mu_foot']*fn.sum()*np.tanh(speed/e['veps'])*vt/max(speed,1e-16)
  hprobe=.01552199860185707
  vtp=v[2:4]+hprobe*v[4:6];sp=np.linalg.norm(vtp)
  wallprobe=-e['mu_probe']*fp*np.tanh(sp/e['veps'])*vtp/max(sp,1e-16)
  wall=wallfoot+wallprobe"""
newsrc=newsrc.replace(oldwall,newwall).replace("A['pivot_height']*wall,","A['pivot_height']*wallfoot+hprobe*wallprobe,")
# Stroke is measured from the free equilibrium; contact/stops still use the internal spring coordinate.
newsrc=newsrc.replace("return Q,fn,fp,x-xf,re,wall,cap,vt","return Q,fn,fp,x-xf,re-free_q,wall,cap,vt")
newsrc=newsrc.replace("ks*max(re-A['probe_stroke'],0.)","ks*max(re-free_q-A['probe_stroke'],0.)")
assert 'invmass@Q' in newsrc and 'wallfoot+hprobe*wallprobe' in newsrc
(R/'cad_local_model.py').write_text(newsrc)
new=types.ModuleType('new_model');new.__file__=str(R/'cad_local_model.py');new.CAD_M=M;new.CAD_MASS=rigidmass
exec(compile(newsrc,new.__file__,'exec'),new.__dict__)
# Persist required input initialisation for an independently importable model.
init="\nCAD_M=np.array("+repr(M.tolist())+")\nCAD_MASS="+repr(rigidmass)+"\n"
p=R/'cad_local_model.py';txt=p.read_text();txt=txt.replace("from scipy.integrate import solve_ivp","from scipy.integrate import solve_ivp"+init);p.write_text(txt)
design=json.loads((R.parent/'research_v3/results/plateau_design.json').read_text());cases=json.loads((R.parent/'research_v3/results/plateau_scenarios.json').read_text())
configs=[('prior_QF',old,design),('CAD_QF',new,design),('CAD_preloaded',new,{**design,'probe_law':'preloaded','probe_preload':.90,'kq':20.,'gap':.0012})]
rows=[];start=time.time()
for case in cases[::8]:
 env={k:v for k,v in case.items() if k!='id'};env['tip_mass']=rigidmass
 for name,mod,d in configs:
  # Same physical mass total for both model definitions; prior_QF uses former isotropic distribution.
  result=mod.simulate({**d,'probe_dry_friction':.1},env)
  rows.append(dict(id=case['id'],configuration=name,**result))
  with (R/'pilot_results.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
  print(case['id'],name,result['success'],round(result['probe_peak'],4),flush=True)
summary={}
for name,_,_ in configs:
 rr=[r for r in rows if r['configuration']==name];summary[name]=dict(n=len(rr),success=sum(r['success'] for r in rr),probe_steady_min=min(r['probe_steady'] for r in rr),probe_steady_max=max(r['probe_steady'] for r in rr),probe_peak_max=max(r['probe_peak'] for r in rr),total_peak_max=max(r['total_peak'] for r in rr))
(R/'pilot_summary.json').write_text(json.dumps(dict(summary=summary,elapsed_seconds=time.time()-start,scope='Exploratory 12 fixed scenarios; CAD local constant inertia metric; no claim of validated performance'),indent=2));print(json.dumps(summary,indent=2))

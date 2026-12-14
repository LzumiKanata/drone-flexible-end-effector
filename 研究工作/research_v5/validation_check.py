from pathlib import Path
import json,csv,sys
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));import cad_local_model as mod
mod.A['probe_stroke']=.004;O=R/'validation';rows=list(csv.DictReader((O/'results.csv').open()));cases=json.loads((O/'scenarios.json').read_text());designs=json.loads((O/'designs.json').read_text());checks=[]
for name,d in designs.items():
 rr=[r for r in rows if r['configuration']==name];worst=max(rr,key=lambda r:float(r['probe_peak']));env={k:v for k,v in cases[int(worst['id'])].items() if k!='id'}
 ref=mod.simulate(d,env,method='Radau',rtol=2e-9,step=.0002);error=abs(ref['probe_peak']-float(worst['probe_peak']))/ref['probe_peak'];assert error<1e-4;checks.append(dict(configuration=name,id=worst['id'],probe_peak_relative_difference=error,steady_absolute_difference=abs(ref['probe_steady']-float(worst['probe_steady']))));print(name,error,flush=True)
(O/'solver_checks.json').write_text(json.dumps(checks,indent=2))

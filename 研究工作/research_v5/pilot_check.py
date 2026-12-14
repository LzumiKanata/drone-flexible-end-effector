from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));import cad_local_model as mod
rows=list(csv.DictReader((R/'pilot_results.csv').open()));cases=json.loads((R.parent/'research_v3/results/plateau_scenarios.json').read_text());design=json.loads((R.parent/'research_v3/results/plateau_design.json').read_text());checks=[]
for group in ['CAD_QF','CAD_preloaded']:
 worst=max([r for r in rows if r['configuration']==group],key=lambda r:float(r['probe_peak']));env={k:v for k,v in cases[int(worst['id'])].items() if k!='id'};env['tip_mass']=mod.CAD_MASS
 d={**design,'probe_dry_friction':.1}
 if group=='CAD_preloaded':d.update(probe_law='preloaded',probe_preload=.9,kq=20.,gap=.0012)
 value=mod.simulate(d,env,method='Radau',rtol=2e-9,step=.0002)
 diff=abs(value['probe_peak']-float(worst['probe_peak']))/value['probe_peak'];assert diff<1e-4
 checks.append(dict(configuration=group,id=worst['id'],peak_relative_difference=diff,steady_absolute_difference=abs(value['probe_steady']-float(worst['probe_steady']))))
(R/'pilot_solver_check.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))

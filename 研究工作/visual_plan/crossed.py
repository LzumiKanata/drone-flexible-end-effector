"""Paired 2x2 ablation. Reuse frozen diagonal simulations; solve missing cells."""
from pathlib import Path
import sys,json,csv
from statistics import median
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'work/research_v3'
sys.path.insert(0,str(SRC))
from coupled import simulate
OUT=ROOT/'outputs/模型图表规划'
cases=json.loads((SRC/'results/plateau_scenarios.json').read_text())
design=json.loads((SRC/'results/designs.json').read_text())['Q']
prior={(int(r['id']),r['group']):r for r in csv.DictReader((SRC/'results/plateau_holdout.csv').open())}
rows=[]
for case in cases:
    env=dict(case)
    ident=env.pop('id')
    for law,gap,prior_group in [('线性',design['gap'],'Q'),('近恒力',.0012,'QF'),('线性',.0012,None),('近恒力',design['gap'],None)]:
        config={**design,'gap':gap}
        if law=='近恒力':config.update(probe_law='plateau',plateau_force=.98)
        values=prior[ident,prior_group] if prior_group else simulate(config,env)
        rows.append(dict(id=ident,law=law,gap_mm=gap*1000,gap_error_mm=env['gap_error']*1000,
            steady=float(values['probe_steady']),peak=float(values['probe_peak']),success=str(values['success'])=='True'))
with (OUT/'四组配对工况.csv').open('w',encoding='utf-8-sig') as stream:
    writer=csv.DictWriter(stream,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
for k in sorted(set((r['law'],r['gap_mm']) for r in rows)):
    group=[r for r in rows if (r['law'],r['gap_mm'])==k]
    print(k,sum(r['success'] for r in group),min(r['steady'] for r in group),max(r['steady'] for r in group),median(abs(r['steady']-1) for r in group),max(r['peak'] for r in group))

from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent
exec((R/'charts.py').read_text().split("F=np.linspace")[0])
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('coupled',R.parent/'research_v3/coupled.py');mod=module_from_spec(spec);spec.loader.exec_module(mod)
S=json.loads((R.parent/'research_v3/results/summary.json').read_text())
k=np.linspace(200,800,121)
bands=np.array([mod.probe_bounds(v,*S['normal_bounds']) for v in k])*1000
lineplot('11_probe_tolerance','探头刚度 / (N/m)','名义突出量 / mm',k.tolist(),[('突出量下界',bands[:,0].tolist()),('突出量上界',bands[:,1].tolist())],(0,5))
old=list(csv.DictReader((R.parent/'research/results/holdout_results.csv').open()))
s=begin();groups=['R','S','H0','P']
for g in groups:s+=dataset(g,[float(r['peak']) for r in old if r['group']==g])
s+="SetDataText('names', ['刚性R','单轴S','复合H0','筛选P'])\n";s=startpage(s);s=panel(s,'g','四种前期配置，各96场景','总反力峰值 / N',(.4,4.6),(0,40))
s+="To('x')\n"+set_('mode','labels')+"To('..')\nAdd('boxplot', name='distribution')\nTo('distribution')\n"
for key_,val in [('values',tuple(groups)),('labels','names'),('whiskermode','min/max'),('Fill/color','#D9E5EC')]:s+=set_(key_,val)
s+="To('..')\n";write('04_numerical_results',s)
print('Extra native projects exported')

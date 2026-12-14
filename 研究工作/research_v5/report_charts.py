from pathlib import Path
import sys,csv,json
R=Path(__file__).resolve().parent
exec((R.parent/'final40/charts.py').read_text().split('F=np.linspace')[0])
OUT=R.parent/'report40_v5/figures';OUT.mkdir(exist_ok=True)
# Cam reflected inertia and paired pilot peak distributions.
s=begin()
for stem,label in [('','B'),('_c','C')]:
 rows=list(csv.DictReader((R/('reflected_inertia'+stem+'.csv')).open()))
 s+=dataset('r'+label,[float(x['retraction_mm']) for x in rows])+dataset('m'+label,[1000*float(x['reflected_mass_kg']) for x in rows])
raw=list(csv.DictReader((R/'cam_inertia_pilot.csv').open()));groups=['no_cam_inertia','roller_R1p5','roller_R2p5']
for i,g in enumerate(groups):s+=dataset('peaks'+str(i),[float(x['probe_peak']) for x in raw if x['configuration']==g])
s+="ImportString('names(text)', '''\n'忽略惯量'\n'R=1.5'\n'R=2.5'\n''')\n"
s=startpage(s,2);s=panel(s,'reflection','探头回缩量 / mm','回缩方向反射质量 / g',(0,4),(0,45))
s=xy(s,'B','rB','mB',COL[1],'滚子半径 1.5 mm');s=xy(s,'C','rC','mC',COL[2],'滚子半径 2.5 mm');s=key(s)+"To('..')\n"
s=panel(s,'peaks','惯量对照，各12组（R单位mm）','探头瞬态峰值 / N',(.4,3.6),(0,6.4));s+="To('x')\n"+set_('mode','labels')+"To('..')\nAdd('boxplot', name='distribution')\nTo('distribution')\n"
for k,v in [('values',tuple('peaks'+str(i) for i in range(3))),('labels','names'),('whiskermode','min/max'),('Fill/color','#D7E6ED')]:s+=set_(k,v)
s+="To('..')\n";write('inertia_comparison',s)
# Current C pitch and compensated working contour, with pressure angle.
rows=list(csv.DictReader((R/'cam_cartridge_c/working_profile.csv').open()));rows=[r for r in rows if 0<=float(r['retraction_mm'])<=4]
s=begin()
for name,key_ in [('pu','pitch_u_mm'),('pv','pitch_v_mm'),('cu','profile_u_mm'),('cv','profile_v_mm'),('r','retraction_mm'),('alpha','pressure_deg')]:s+=dataset(name,[float(v[key_]) for v in rows])
s=startpage(s,2);s=panel(s,'contour','轮廓坐标 u / mm','轮廓坐标 v / mm',(0,16),(-2,14));s+=set_('aspect',1)
s=xy(s,'pitch','pu','pv',COL[0],'滚子中心节曲线');s=xy(s,'surface','cu','cv',COL[2],'滚子补偿后工作轮廓');s=key(s)+"To('..')\n"
s=panel(s,'pressure','回缩量 / mm','理论压力角 / °',(0,4),(0,35));s=xy(s,'angle','r','alpha',COL[2]);write('cam_c',s)
print('Two Veusz report figures prepared')

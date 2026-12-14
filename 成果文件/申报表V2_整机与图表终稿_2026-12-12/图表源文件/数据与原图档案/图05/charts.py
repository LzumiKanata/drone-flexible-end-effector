from pathlib import Path
import sys,csv,json,math
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'research/python_deps'))
import numpy as np
exec((R.parent/'figure5/native_charts.py').read_text().split("s=header()\nfor i,")[0])
OUT=R/'figures';OUT.mkdir(exist_ok=True)
DATA=R.parent/'research_v3/results'
COL=['#4578B4','#DC8640','#248E85','#8062A5']
def read(name):return list(csv.DictReader((DATA/(name+'.csv')).open()))
def begin():
 return "# Veusz 4.2.1 native plot document\n"+set_('width','17cm')+set_('height','10cm')+set_('StyleSheet/Font/font','Heiti SC')+set_('StyleSheet/Font/size','10pt')
def startpage(s,cols=1):
 s+="Add('page', name='p')\nTo('p')\n"
 if cols>1:
  s+="Add('grid', name='panels')\nTo('panels')\n"+set_('columns',cols)
  for m in ['leftMargin','rightMargin','topMargin','bottomMargin']:s+=set_(m,'0cm')
 return s
def panel(s,name,xlabel,ylabel,xrange,yrange):
 s+=f"Add('graph', name='{name}')\nTo('{name}')\n"
 for k,v in [('leftMargin','1.65cm'),('rightMargin','.35cm'),('topMargin','.45cm'),('bottomMargin','1.55cm')]:s+=set_(k,v)
 for ax,lab,lim in [('x',xlabel,xrange),('y',ylabel,yrange)]:
  s+=f"To('{ax}')\n"+set_('label',lab)+set_('min',lim[0])+set_('max',lim[1])
  s+=set_('Label/size','10pt')+set_('TickLabels/size','9pt')
  if ax=='y':s+=set_('GridLines/hide',False)+set_('GridLines/color','#E5E9ED')
  s+="To('..')\n"
 return s
def xy(s,name,x,y,color,key='',points=False,style='solid'):
 s+=f"Add('xy', name='{name}')\nTo('{name}')\n"
 for k,v in [('xData',x),('yData',y),('key',key),('PlotLine/color',color),('PlotLine/style',style),('PlotLine/width','1.3pt'),('PlotLine/hide',points),('marker','circle' if points else 'none'),('markerSize','2pt'),('MarkerLine/hide',True),('MarkerFill/color',color)]:s+=set_(k,v)
 return s+"To('..')\n"
def key(s):
 return s+"Add('key', name='legend')\nTo('legend')\n"+set_('Border/hide',True)+set_('Background/hide',True)+set_('Text/size','9pt')+set_('horzPosn','left')+set_('vertPosn','top')+"To('..')\n"
def write(name,s): (OUT/(name+'.vsz')).write_text(s)
def lineplot(name,xlab,ylab,xvals,series,yrange=None):
 s=begin()+dataset('x',xvals)
 for i,(label,ys) in enumerate(series):s+=dataset('y'+str(i),ys)
 vals=[v for _,ys in series for v in ys];lo,hi=min(vals),max(vals)
 s=startpage(s);s=panel(s,'g',xlab,ylab,(min(xvals),max(xvals)),yrange or (min(0,lo),hi+(hi-lo)*.35))
 for i,(label,_) in enumerate(series):s=xy(s,'line'+str(i),'x','y'+str(i),COL[i%4],label)
 write(name,key(s))
F=np.linspace(3,8,161)
lineplot('10_force_budget','总反力下界 / N','名义切向刚度 / (N/m)',F.tolist(),[
 ('抗扰要求下界',[388.8888889]*len(F)),('计入探头分流的上界',((.35*F-.25*1.2-.1)/.0033).tolist()),('忽略探头分流的上界',((.35*F-.1)/.0033).tolist())],(200,850))
x=np.linspace(0,4,161)
lineplot('force_law','探头回缩量 / mm','准静态恢复力 / N',x.tolist(),[('线性芯 350 N/m',(.35*x).tolist()),('近恒力目标',(.98*np.tanh(x/.25)+.02*x).tolist())],(0,1.9))
rows=read('boundary_cases');s=begin()+dataset('case',range(1,9))
for g in ['P0','Q','QF']:s+=dataset(g,[float(r['static_friction_margin']) for r in rows if r['group']==g])
s=startpage(s);s=panel(s,'g','规定边界工况编号','末段保守摩擦余量 / N',(1,8),(-.4,.95))
for i,(g,label) in enumerate([('P0','前期参数 P0'),('Q','联合筛选 Q'),('QF','近恒力 QF')]):s=xy(s,'m'+g,'case',g,COL[i],label)
write('boundary',key(s))
cam=read('cam_pitch_curve');work=[r for r in cam if r['working']=='True']
s=begin()
for name,keyname in [('r','retraction_mm'),('x','pitch_x_mm'),('y','pitch_y_mm'),('a','pressure_angle_deg')]:s+=dataset(name,[float(r[keyname]) for r in work])
s=startpage(s,2);s=panel(s,'pitch','节曲线 x / mm','节曲线 y / mm',(6,9),(.5,10))
s=xy(s,'profile','x','y',COL[0]);s+="To('..')\n";s=panel(s,'angle','回缩量 / mm','理论压力角 / °',(.5,4),(0,35));s=xy(s,'pressure','r','a',COL[2])
write('cam',s)
en=np.load(DATA/'energy_release.npz')
lineplot('energy','时间 / s','总机械能 / mJ',en['time'].tolist(),[('无外部输入释放算例',(en['energy']*1000).tolist())],(0,6))
s=begin()
for g in ['P0','Q','QF']:
 tr=np.load(DATA/('trace_'+g+'.npz'));s+=dataset('t', (tr['time']*1000).tolist())
 s+=dataset('N'+g,tr['total_force'].tolist())+dataset('P'+g,tr['probe_force'].tolist())
s=startpage(s,2)
for j,(fld,ylabel,yr) in enumerate([('N','总反力 / N',(0,12)),('P','探头反力 / N',(0,3.4))]):
 s=panel(s,'g'+str(j),'首次接触后时间 / ms',ylabel,(0,160),yr)
 for i,g in enumerate(['P0','Q','QF']):s=xy(s,g+'plot'+str(j),'t',fld+g,COL[i],g)
 s=key(s)
 if j==0:s+="To('..')\n"
write('14_coupled_response',s)
# Native boxplot widgets, same 120 paired cases.
s=begin();rs=read('holdout')
for i,g in enumerate(['P0','Q','Q_rigid_probe']):
 rr=[r for r in rs if r['group']==g]
 for fld in ['total_peak','probe_steady']:s+=dataset(fld+g,[float(r[fld]) for r in rr])
s+="SetDataText('names', ['P0','Q','Q-R'])\n";s=startpage(s,2)
for j,(fld,lab,yr) in enumerate([('total_peak','总反力峰值 / N',(0,22)),('probe_steady','稳定段探头力 / N',(.5,2.8))]):
 s=panel(s,'g'+str(j),'三种配置，各120场景',lab,(.4,3.6),yr)
 s+="To('x')\n"+set_('mode','labels')+"To('..')\nAdd('boxplot', name='distribution')\nTo('distribution')\n"
 for k,v in [('values',tuple(fld+g for g in ['P0','Q','Q_rigid_probe'])),('labels','names'),('whiskermode','min/max'),('Fill/color','#D7E6ED')]:s+=set_(k,v)
 s+="To('..')\n"
 if j==0:s+="To('..')\n"
write('holdout',s)
# Equal-stiffness, all-contact load allocation regime maps.
rs=read('four_contact_map');s=begin()
for g in ['P0','Q']:
 arr=np.array([r['feasible']=='True' for r in rs if r['group']==g],dtype=int).reshape(25,51)
 s+=f"SetData2D('{g}', {arr.tolist()!r}, xrange=(0,5), yrange=(0,12))\n"
s=startpage(s,2)
for i,g in enumerate(['P0','Q']):
 s=panel(s,'regime'+g,'定位误差 / mm','初始姿态误差 / °',(0,5),(0,12))
 s+=f"Add('image', name='map', data='{g}', min=0, max=1, colorMap='bluegreen')\n"
 if i==0:s+="To('..')\n"
write('12_four_contact',s)
print('Native chart projects generated')

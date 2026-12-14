from pathlib import Path
import csv
OUT=Path('outputs/05_新版图稿')
rows=list(csv.DictReader(open('outputs/02_研究数据/四组配对工况.csv',encoding='utf-8-sig')))
palette=['#4174BC','#EE963A','#7E62A3','#259A8C']
groups=[('线性',1.2),('近恒力',1.2),('线性',2.52199860185707),('近恒力',2.52199860185707)]
def set_(key,val):return 'Set('+repr(key)+', '+repr(val)+')\n'
def dataset(name,vals):
 return 'ImportString('+repr(name+'(numeric)')+", '''\n"+'\n'.join(str(v) for v in vals)+"\n''')\n"
def header():
 s="# Veusz 4.2.1 native document. Data imported from paired simulations.\n"
 s+=set_('width','17cm')+set_('height','11cm')+set_('StyleSheet/Font/font','Heiti SC')+set_('StyleSheet/Font/size','10pt')
 return s
def graph(s,xlab,ylab,xmin,xmax,ymin,ymax):
 s+="Add('page', name='page1')\nTo('page1')\nAdd('graph', name='graph1')\nTo('graph1')\n"
 for k,v in [('leftMargin','1.7cm'),('bottomMargin','1.6cm'),('topMargin','.5cm'),('rightMargin','.4cm')]:s+=set_(k,v)
 for ax,lab,mi,ma in [('x',xlab,xmin,xmax),('y',ylab,ymin,ymax)]:
  s+=f"To('{ax}')\n"
  for k,v in [('label',lab),('min',mi),('max',ma),('Label/size','11pt'),('TickLabels/size','10pt')]:s+=set_(k,v)
  if ax=='y':s+=set_('GridLines/hide',False)+set_('GridLines/color','#E1E6EC')
  s+="To('..')\n"
 return s
s=header()
for i,(law,gap) in enumerate(groups):
 rr=[r for r in rows if r['law']==law and float(r['gap_mm'])==gap]
 s+=dataset('error'+str(i),[float(r['gap_error_mm']) for r in rr])+dataset('force'+str(i),[float(r['steady']) for r in rr])
s=graph(s,'探头安装误差 / mm（负值表示比设定位置更短）','稳定接触时的探头力 / N',-.55,.55,.2,1.70)
for bound in [.8,1.2]:
 s+=f"Add('function', name='limit{bound}')\nTo('limit{bound}')\n"+set_('function',str(bound))+set_('Line/color','#718796')+set_('Line/style','dashed')+"To('..')\n"
for i,(law,gap) in enumerate(groups):
 name='observations'+str(i);s+=f"Add('xy', name='{name}')\nTo('{name}')\n"
 for k,v in [('xData','error'+str(i)),('yData','force'+str(i)),('marker','circle' if law=='线性' else 'diamond'),('markerSize','2.5pt'),('PlotLine/hide',True),('MarkerLine/hide',True),('MarkerFill/color',palette[i]),('key',f'{law}芯，名义突出量 {gap:.3f} mm')]:s+=set_(k,v)
 s+="To('..')\n"
s+="Add('key', name='legend')\nTo('legend')\n"+set_('Border/hide',True)+set_('Background/hide',True)+set_('horzPosn','left')+set_('vertPosn','top')+set_('Text/size','9pt')+"To('..')\n"
(OUT/'A_安装误差与实际探头力.vsz').write_text(s)

s=header()+dataset('position',[1,2])+dataset('linear',[0,90])+dataset('flat',[96,96])
s+="ImportString('category(text)', \'\'\'\n'突出量 1.200 mm'\n'突出量 2.522 mm'\n\'\'\')\n"
s=graph(s,'探头比支撑足多伸出的设定长度','满足全部设定条件的工况数 / 组',.5,2.5,0,128)
s+="To('x')\n"+set_('mode','labels')+"To('..')\n"
s+="Add('bar', name='result')\nTo('result')\n"+set_('lengths',('linear','flat'))+set_('posn','position')+set_('keys',('线性芯','近恒力芯'))+set_('labels','category')+set_('BarFill/fills',[('solid','#4174BC',False),('solid','#259A8C',False)])+"To('..')\n"
s+="Add('key', name='legend')\nTo('legend')\n"+set_('Border/hide',True)+set_('Background/hide',True)+set_('horzPosn','left')+set_('vertPosn','top')+"To('..')\n"
for i,(x,y,label) in enumerate([(.82,4,'0 / 96'),(1.18,100,'96 / 96'),(1.82,94,'90 / 96'),(2.18,100,'96 / 96')]):
 s+=f"Add('label', name='count{i}')\nTo('count{i}')\n"
 for k,v in [('label',label),('xPos',[(x-.5)/2]),('yPos',[y/128]),('alignHorz','centre'),('Text/size','11pt')]:s+=set_(k,v)
 s+="To('..')\n"
(OUT/'B_四种配置通过工况数.vsz').write_text(s)

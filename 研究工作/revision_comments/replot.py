"""Native Veusz replot: categorical paired cases and geometrically referenced cam."""
from pathlib import Path
import sys,csv,json,itertools,hashlib
R=Path(__file__).resolve().parent
exec((R.parent/'final40/charts.py').read_text().split('F=np.linspace')[0])
OUT=R/'figures';DATA=R.parent/'research_v3/results'
def label(s,name,text,x,y,size='11pt'):
 s+=f"Add('label', name='{name}')\nTo('{name}')\n"
 for a,b in [('label',text),('xPos',[x]),('yPos',[y]),('Text/size',size),('Text/color','#202831')]:s+=set_(a,b)
 return s+"To('..')\n"
def style_panel(s):
 for ax in ['x','y']:
  s+=f"To('{ax}')\n"+set_('TickLabels/size','10pt')+set_('Label/size','11pt')+set_('MinorTicks/hide',True)+"To('..')\n"
 return s
rows=list(csv.DictReader((DATA/'boundary_cases.csv').open()));s=begin()+set_('width','20cm')+set_('height','12cm')
groups=['P0','Q','QF'];palette=['#0072B2','#D55E00','#009E73'];markers=['circle','square','diamond'];offset=[-.18,0,.18]
for i,g in enumerate(groups):
 rs=[r for r in rows if r['group']==g];s+=dataset(g+'case',[int(r['id'])+1+offset[i] for r in rs])
 for fld in ['static_friction_margin','probe_steady']:s+=dataset(g+fld,[float(r[fld]) for r in rs])
s=startpage(s,2)
for j,(field,xlab,xr) in enumerate([('static_friction_margin','末段保守摩擦余量 / N',(-.4,1.3)),('probe_steady','稳定段探头力 / N',(.75,1.3))]):
 s=panel(s,'cases'+str(j),xlab,'离散规定工况编号',(xr),(.4,8.6));s=style_panel(s)+set_('topMargin','.9cm')
 s+="To('y')\n"+set_('MajorTicks/manualTicks',list(range(1,9)))+"To('..')\n"
 for i,g in enumerate(groups):
  s=xy(s,'observations'+g,g+field,g+'case',palette[i],g,points=True)
  s+="To('observations"+g+"')\n"+set_('marker',markers[i])+set_('markerSize','4.7pt')+set_('MarkerLine/hide',False)+set_('MarkerLine/color',palette[i])+set_('MarkerFill/color','#FFFFFF')+"To('..')\n"
 bounds=[0.] if j==0 else [.8,1.2]
 for k,bound in enumerate(bounds):
  s+=dataset('limitx'+str(j)+str(k),[bound,bound])+dataset('limity'+str(j)+str(k),[.4,8.6])
  s=xy(s,'limit'+str(k),'limitx'+str(j)+str(k),'limity'+str(j)+str(k),'#66717C',style='dashed')
 s=label(s,'panel','('+('a' if j==0 else 'b')+')',.03,1.045)
 if j==0:
  s=key(s);s+="To('..')\n"
write('boundary',s)
# All eight categorical settings are explicitly traceable to the generating loop.
case_rows=[]
for i,(kf,pf,d) in enumerate(itertools.product([.9,1.1],[.95,1.05],[.003,.007])):
 row={'case':i+1,'stiffness_scale':kf,'preload_scale':pf,'normal_command_mm':d*1000}
 for g in groups:
  raw=next(r for r in rows if int(r['id'])==i and r['group']==g)
  row[g+'_margin_N']=float(raw['static_friction_margin']);row[g+'_probe_N']=float(raw['probe_steady'])
 case_rows.append(row)
with (R/'boundary_traceable.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=case_rows[0]);w.writeheader();w.writerows(case_rows)
# Cam geometry: actual analytical working flank, closure and hub; shown in cam-fixed coordinates.
cr=list(csv.DictReader((R.parent/'research_v5/cam_cartridge_c/working_profile.csv').open()))
rr=[r for r in cr if -1e-9<=float(r['retraction_mm'])<=4+1e-9]
s=begin()+set_('width','20cm')+set_('height','11.5cm')
for ds,col in [('pu','pitch_u_mm'),('pv','pitch_v_mm'),('cu','profile_u_mm'),('cv','profile_v_mm'),('r','retraction_mm'),('pressure','pressure_deg')]:s+=dataset(ds,[float(r[col]) for r in rr])
tt=np.linspace(0,2*np.pi,181)
s+=dataset('hubu',4.1*np.cos(tt))+dataset('hubv',4.1*np.sin(tt))
end=np.arctan2(float(cr[-1]['profile_v_mm']),float(cr[-1]['profile_u_mm']));start=np.arctan2(float(cr[0]['profile_v_mm']),float(cr[0]['profile_u_mm']));arc=np.linspace(end,start,60)
closure_u=[float(cr[-1]['profile_u_mm'])]+list(3.5*np.cos(arc))+[float(cr[0]['profile_u_mm'])]
closure_v=[float(cr[-1]['profile_v_mm'])]+list(3.5*np.sin(arc))+[float(cr[0]['profile_v_mm'])]
s+=dataset('closureu',closure_u)+dataset('closurev',closure_v)
for i,retraction in enumerate([0,2,4]):
 a=min(rr,key=lambda z:abs(float(z['retraction_mm'])-retraction));u,vv=float(a['pitch_u_mm']),float(a['pitch_v_mm'])
 s+=dataset('ru'+str(i),u+2.5*np.cos(tt))+dataset('rv'+str(i),vv+2.5*np.sin(tt))
 s+=dataset('rayu'+str(i),[0,u])+dataset('rayv'+str(i),[0,vv])
s=startpage(s,2);s=panel(s,'geometry','凸轮固连坐标 u / mm','凸轮固连坐标 v / mm',(-5,19),(-5,19));s=style_panel(s)+set_('aspect',1)+set_('topMargin','.9cm')
s=xy(s,'hub','hubu','hubv','#202831');s=xy(s,'closure','closureu','closurev','#A0A6AD',style='dotted')
s=xy(s,'pitch','pu','pv','#7B8791','滚子中心轨迹',style='dashed');s=xy(s,'working','cu','cv','#0072B2','实际工作轮廓')
for i in range(3):
 s=xy(s,'roller'+str(i),'ru'+str(i),'rv'+str(i),'#D55E00');s=xy(s,'ray'+str(i),'rayu'+str(i),'rayv'+str(i),'#B4BBC1',style='dotted')
for ident,text,x,y in [('origin','O',.15,.15),('r0','r = 0',.8,.16),('r2','2 mm',.7,.6),('r4','4 mm',.36,.76),('panel','(a)',.03,1.055)]:s=label(s,ident,text,x,y,'10pt')
s=key(s)+"To('..')\n";s=panel(s,'pressure','探头回缩量 r / mm','压力角 α / °',(-.1,4.1),(0,30));s=style_panel(s)+set_('topMargin','.9cm')
s=xy(s,'pressurelaw','r','pressure','#0072B2')
sel=[min(rr,key=lambda z:abs(float(z['retraction_mm'])-x)) for x in [0,1,2,3,4]]
s+=dataset('checkr',[float(z['retraction_mm']) for z in sel])+dataset('checka',[float(z['pressure_deg']) for z in sel])
s=xy(s,'locations','checkr','checka','#0072B2',points=True);s+="To('locations')\n"+set_('markerSize','4pt')+set_('MarkerLine/hide',False)+set_('MarkerLine/color','#0072B2')+set_('MarkerFill/color','#FFFFFF')+"To('..')\n"
s=label(s,'max','工作段最大 24.57°',.37,.9);s=label(s,'panel','(b)',.03,1.055)
write('cam_c',s)
(R/'chart_traceability.json').write_text(json.dumps({'boundary_source_sha256':hashlib.sha256((DATA/'boundary_cases.csv').read_bytes()).hexdigest(),'cam_source_sha256':hashlib.sha256((R.parent/'research_v5/cam_cartridge_c/working_profile.csv').read_bytes()).hexdigest(),'categorical_cases_connected':False,'boundary_rows':len(rows),'no_experimental_claim':True},indent=2))
print('Veusz: categorical boundary and geometrically referenced cam prepared')

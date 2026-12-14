from pathlib import Path
import json
R=Path(__file__).resolve().parent
exec((R/'charts.py').read_text().split("F=np.linspace")[0])
s=begin();r=np.linspace(0,4,161)
s+=dataset('r',r.tolist())+dataset('linear',(.35*r).tolist())+dataset('flat',(.98*np.tanh(r/.25)+.02*r).tolist())
summary=json.loads((R/'results/probe_friction_summary.json').read_text())
for k,col in [('f','friction_N'),('lo','probe_min'),('hi','probe_max')]:s+=dataset(k,[a[col] for a in summary])
s=startpage(s,2)
s=panel(s,'law','回缩量 / mm','准静态恢复力 / N',(0,4),(0,1.8))
s=xy(s,'l','r','linear',COL[0],'线性芯')
s=xy(s,'q','r','flat',COL[1],'近恒力目标');s=key(s);s+="To('..')\n"
s=panel(s,'friction','探头内摩擦 / N','96场景稳定力 / N',(0,.4),(.5,1.55))
s=xy(s,'lower','f','lo',COL[0],'场景最小值')
s=xy(s,'upper','f','hi',COL[2],'场景最大值');s=key(s)
for bound in [.8,1.2]:
 s+=f"Add('function', name='limit{bound}')\nTo('limit{bound}')\n"+set_('function',str(bound))+set_('Line/color','#B95B4B')+set_('Line/style','dashed')+"To('..')\n"
write('force_law',s)
p=R/'figures/cam.vsz';s=p.read_text().replace("To('pitch')","To('pitch')\nSet('aspect', 0.2857142857)");p.write_text(s)

from pathlib import Path
import sys,os
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'python_deps'));os.environ['MPLCONFIGDIR']=str(R/'mplconfig')
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon,Circle,FancyArrowPatch
from matplotlib.font_manager import fontManager,FontProperties
fontManager.addfont('/System/Library/Fonts/STHeiti Medium.ttc');plt.rcParams.update({'font.family':[FontProperties(fname='/System/Library/Fonts/STHeiti Medium.ttc').get_name(),'DejaVu Sans'],'font.size':10,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
f=plt.figure(figsize=(7.4,5.3));gs=f.add_gridspec(2,2,height_ratios=[1,1.1],wspace=.32,hspace=.5);ax=f.add_subplot(gs[0,:]);b=f.add_subplot(gs[1,0]);c=f.add_subplot(gs[1,1]);ax.set(xlim=(0,10),ylim=(-.6,3.4));ax.axis('off');ax.set_title('(a) 平台—末端双质量法向模型',loc='left',fontsize=11,pad=12)
for x,w,lab,col in [(1,1.1,'M','#e6ecef'),(6.1,.9,'m','#dcece6')]:ax.add_patch(Rectangle((x,.6),w,1.1,fc=col,ec='#50616b'));ax.text(x+w/2,1.15,lab,ha='center',va='center',fontsize=12)
ax.text(1.55,2.15,'平台等效质量',ha='center');ax.text(6.55,2.15,'末端运动质量',ha='center')
x=np.linspace(2.1,6.1,100);ax.plot(x,1.45+.14*np.sin(np.linspace(0,12*np.pi,100)),c='#287b9e',lw=1.2);ax.plot([2.1,3.8,3.8,4.8,4.8,6.1],[.85,.85,1.05,1.05,.85,.85],c='#b56d2b',lw=1.2)
ax.text(4.1,2.8,'预紧 F₀ · 刚度 kₙ · 阻尼 cₙ',ha='center');ax.text(4.1,.1,'相对压缩 x；增量行程12 mm',ha='center',fontsize=9)
ax.add_patch(Rectangle((8.5,.2),.18,2,fc='#cbd2d6',ec='#707e87',hatch='////'));ax.plot([7,8.5],[1.15,1.15],c='#505c66');ax.text(8.0,2.75,'共同界面 Kc、Cc',ha='center',fontsize=9);ax.text(8.6,-.25,'壁面',ha='center',fontsize=9)
ax.add_patch(FancyArrowPatch((.1,1.15),(.95,1.15),arrowstyle='-|>',mutation_scale=10,color='#287b9e'));ax.text(.1,1.8,'输入 u',fontsize=9);ax.add_patch(FancyArrowPatch((6.4,2.45),(7.4,2.45),arrowstyle='-|>',mutation_scale=10,color='#505c66'));ax.text(7.8,2.45,'法向 n',fontsize=9,va='center')
a=20;p=np.arange(3)*2*np.pi/3;r=np.c_[a*np.cos(p),a*np.sin(p)];b.add_patch(Polygon(r,fc='#e6efea',ec='#23735c'));b.add_patch(Circle((0,0),10,fill=False,ls='--',ec='#b56d2b'));b.scatter(r[:,0],r[:,1],s=45,c='#23735c');b.scatter(4,3,marker='+',s=70,c='#b56d2b');b.text(7,3,'压力中心',fontsize=9);b.set(aspect='equal',xlim=(-24,27),ylim=(-24,25),xlabel='切向 t / mm',ylabel='切向 b / mm');b.set_title('(b) 三点足环支撑区域',fontsize=11,loc='left',pad=10);b.tick_params(labelsize=9)
c.axis('off');c.text(0,.92,'全接触分支的检查条件',fontsize=11,weight='bold');c.text(0,.72,'三点足环半径 a = 20 mm\n各足法向载荷均为正\n压力中心位于支撑三角形内\n切向载荷不超过摩擦限制',va='top',fontsize=10,linespacing=1.8);c.text(0,-.12,'法向瞬态与准静态倾转分别计算；\n未将其等同于飞行动态验证。',fontsize=9,color='#66747e',va='bottom',linespacing=1.5)
f.subplots_adjust(bottom=.12,top=.92,left=.07,right=.97)
for ext in ['png','svg','pdf']:f.savefig(R/'figures'/('03_mechanics.'+ext),dpi=360,bbox_inches='tight',facecolor='white')

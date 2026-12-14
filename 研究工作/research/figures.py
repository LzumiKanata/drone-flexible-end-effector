from pathlib import Path
import sys,os,json,csv
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'python_deps'));os.environ['MPLCONFIGDIR']=str(ROOT/'mplconfig')
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,Polygon,FancyArrowPatch
from matplotlib.font_manager import FontProperties,fontManager
fontManager.addfont('/System/Library/Fonts/STHeiti Medium.ttc')
plt.rcParams.update({'font.family':[FontProperties(fname='/System/Library/Fonts/STHeiti Medium.ttc').get_name(),'DejaVu Sans'],'font.size':11,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'svg.fonttype':'none','pdf.fonttype':42})
OUT=ROOT/'figures';OUT.mkdir(exist_ok=True);S=json.load(open(ROOT/'results/summary.json'));P=S['best'];A=json.load(open(ROOT/'results/assumptions.json'))
C=['#555d66','#287b9e','#ba6b2a','#23735c'];groups=['R','S','H0','P'];labels=['刚性 R','单轴弹性 S','原复合方案 H0','筛选方案 P']
def save(fig,name):
 for ext in ['png','svg','pdf']:fig.savefig(OUT/(name+'.'+ext),dpi=360,bbox_inches='tight',facecolor='white')
 plt.close(fig)
def title(ax,s):ax.set_title(s,loc='left',fontsize=12,fontweight='bold',pad=12)
def arrow(ax,a,b,c='#29343e',ls='-'):ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=12,lw=1.1,color=c,linestyle=ls))
# Mechanically meaningful diagrams rather than process decoration.
f,(ax,b)=plt.subplots(1,2,figsize=(7.4,3.8),gridspec_kw={'width_ratios':[1.5,1]});f.subplots_adjust(wspace=.22)
ax.set(xlim=(-.2,10),ylim=(-1.5,5));ax.axis('off');title(ax,'(a) 平台—末端双质量接触模型')
ax.add_patch(Rectangle((.5,1),1.4,1.3,fc='#e8edf0',ec='#47515b'));ax.text(1.2,1.65,'平台等效\n质量 M',ha='center',va='center')
ax.add_patch(Rectangle((6.2,1.15),1.2,1,fc='#dbece7',ec=C[3]));ax.text(6.8,1.65,'末端\n质量 m',ha='center',va='center')
xs=np.linspace(2,5.9,101);ys=2.1+.18*np.sin(np.linspace(0,12*np.pi,101));ax.plot(xs,ys,c=C[1],lw=1.3);ax.plot([2,3.5,3.5,4.5,4.5,5.9],[1.3,1.3,1.45,1.45,1.3,1.3],c=C[2],lw=1.3)
ax.text(4,2.9,'预紧 F₀ · 刚度 kₙ · 阻尼 cₙ',ha='center');ax.text(4,.5,'相对压缩 x；机械行程 12 mm',ha='center',fontsize=10)
ax.add_patch(Rectangle((8.9,.2),.25,3,fc='#d9dfe2',hatch='///',ec='#8c959d'));ax.plot([7.4,8.8],[1.65,1.65],c='#323c45');ax.text(8.4,3.7,'同一接触界面\nKc，Cc',ha='center');ax.text(9.3,-.4,'壁面',ha='center')
arrow(ax,(0,1.7),(.45,1.7),C[1]);ax.text(.6,3.4,'相同轨迹与平台阻抗',fontsize=10);arrow(ax,(6.3,3.1),(7.3,3.1));ax.text(6.8,3.5,'法向 n',ha='center');ax.text(.3,-1,'数值模型：非飞行动力学；参数均为设计场景假设。',fontsize=10,color='#626d75')
a=.020;phi=np.arange(3)*2*np.pi/3;r=np.c_[a*np.cos(phi),a*np.sin(phi)]*1000;b.add_patch(Polygon(r,fc='#eaf0ed',ec=C[3],lw=1.5));b.add_patch(Circle((0,0),10,fill=False,ls='--',ec=C[2]));b.scatter(r[:,0],r[:,1],s=100,c=C[3],zorder=3);b.scatter([4],[3],marker='+',s=100,c=C[2]);b.text(5,3,'压力中心',fontsize=10);b.text(-21,-24,'三点足环：半径 a = 20 mm\n压力中心必须位于支撑三角形内',fontsize=10);b.set(xlim=(-25,27),ylim=(-28,27),aspect='equal',xlabel='切向 t / mm',ylabel='切向 b / mm');title(b,'(b) 全接触支撑约束')
save(f,'03_mechanics')
# Actual computed traces, common conditions.
f,axs=plt.subplots(2,2,figsize=(7.4,6.4));f.subplots_adjust(hspace=.62,wspace=.44)
for g,lab,c in zip(groups,labels,C):
 tr=np.load(ROOT/'results'/('trace_'+g+'.npz'));axs[0,0].plot(tr['time']*1000,tr['force'],label=lab,c=c,lw=1.5);axs[0,1].plot(tr['time']*1000,tr['compression']*1000,c=c,lw=1.5)
axs[0,0].set(xlim=(0,160),xlabel='首次接触后的时间 / ms',ylabel='法向力 / N');axs[0,0].axhspan(3,8,color=C[3],alpha=.08);axs[0,0].legend(fontsize=9,frameon=False,ncol=2);title(axs[0,0],'(a) 名义工况法向力')
axs[0,1].set(xlim=(0,160),xlabel='时间 / ms',ylabel='机构增量行程 / mm');axs[0,1].axhline(12,c='#8d959b',ls='--',lw=.9);title(axs[0,1],'(b) 相同行程约束')
rows=list(csv.DictReader(open(ROOT/'results/holdout_results.csv')));rng=np.random.default_rng(10)
for i,g in enumerate(groups):
 rr=[r for r in rows if r['group']==g];val=np.array([float(r['peak']) for r in rr]);axs[1,0].scatter(i+rng.uniform(-.19,.19,len(val)),val,s=9,alpha=.4,color=C[i],edgecolors='none');axs[1,0].plot([i-.22,i+.22],[np.median(val)]*2,c=C[i],lw=3)
 val=np.array([float(r['steady']) for r in rr]);axs[1,1].scatter(i+rng.uniform(-.19,.19,len(val)),val,s=9,alpha=.4,color=C[i],edgecolors='none');axs[1,1].plot([i-.22,i+.22],[np.median(val)]*2,c=C[i],lw=3)
for a in axs[1]:a.set_xticks(range(4),groups);a.set_xlabel('共同的 96 组独立测试场景')
axs[1,0].axhline(20,c='#8d959b',ls='--',lw=.9);axs[1,0].set_ylabel('接触峰值 / N');title(axs[1,0],'(c) 峰值分布：每点为一次仿真')
axs[1,1].axhspan(3,8,color=C[3],alpha=.08);axs[1,1].set_ylabel('稳态力 / N');title(axs[1,1],'(d) 稳态力窗口 3–8 N')
f.text(.12,-.015,'共同假设：M=0.6–1.0 kg，m=0.05–0.15 kg；速度0.04–0.20 m/s；压入指令3–7 mm。\n阴影为假设工作力窗口；结果为数值研究，不能作为样机性能。',fontsize=10,color='#626d75');save(f,'04_numerical_results')
# Feasible design ranges and nonlinear unilateral spatial condition.
f,axs=plt.subplots(1,3,figsize=(7.4,3.8));f.subplots_adjust(wspace=.4,bottom=.30)
F=np.linspace(2,8,200);lo=np.full_like(F,P['kt_low']);hi=(.35*F-A['guide_friction_budget'])/.003/1.1
axs[0].fill_between(F,lo,hi,where=hi>=lo,fc=C[3],alpha=.17);axs[0].plot(F,hi,c=C[3],label='摩擦允许上限');axs[0].axhline(lo[0],c=C[2],ls='--',label='抗扰允许下限');axs[0].plot(P['min_steady'],P['kt'],'o',c=C[3]);axs[0].set(xlabel='稳态力下界 / N',ylabel='名义切向刚度 / (N/m)',ylim=(0,900));axs[0].legend(frameon=False,fontsize=8);title(axs[0],'(a) 切向刚度可行带')
rr=list(csv.DictReader(open(ROOT/'results/contact_envelope.csv')))
for ax,g,ttl in zip(axs[1:],['H0','P'],['(b) 原参数 H0','(c) 筛选参数 P']):
 a=[r for r in rr if r['group']==g];Z=np.array([r['feasible']=='True' for r in a]).reshape(49,61)
 ax.pcolormesh(np.linspace(0,6,61),np.linspace(0,12,49),Z,shading='nearest',cmap=matplotlib.colors.ListedColormap(['#eee9e5','#459178']),vmin=0,vmax=1,rasterized=True)
 ax.set(xlabel='切向定位误差 / mm',ylabel='初始姿态误差 / °');title(ax,ttl)
f.text(.09,.035,'绿色：在此准静态模型内同时满足摩擦、残余倾角≤1°及各足承载≥总力5%。\n取24个误差方位、最低摩擦系数0.35；不是飞行接触成功率。',fontsize=10,color='#626d75');save(f,'05_feasible_envelope')
# Test design in plan + protocol.
f,(ax,b)=plt.subplots(1,2,figsize=(7.4,4.0),gridspec_kw={'width_ratios':[1.1,1]});f.subplots_adjust(wspace=.18)
ax.axis('off');ax.set(xlim=(0,10),ylim=(0,6));title(ax,'(a) 台架测量关系')
ax.add_patch(Rectangle((.5,1),7,.5,fc='#e6eaed',ec='#687580'));ax.add_patch(Rectangle((2,1.5),1.3,2,fc='#dce9ee',ec=C[1]));ax.plot([3.3,6.8],[2.5,2.5],c='#343d46',lw=2);ax.add_patch(Rectangle((6.8,2.1),.5,.8,fc='#dcece5',ec=C[3]));ax.plot([7.5,7.5],[1,4.7],c='#4f5b64',lw=4);ax.annotate('末端样件',xy=(7.05,2.8),xytext=(5.7,3.9),fontsize=10,ha='center',arrowprops={'arrowstyle':'-','color':'#626d75'});ax.text(8.1,4.8,'可换壁面',ha='center');arrow(ax,(1,2.4),(1.9,2.4),C[1]);ax.text(2.65,2.9,'驱动\n平台',fontsize=10,ha='center',va='center');arrow(ax,(5.1,3.1),(5.1,4.3),C[2]);ax.text(5.1,5.5,'力 / 位移 / 姿态\n同步采集',ha='center',fontsize=10);ax.text(.4,.2,'预试冻结速度、角度、工作力窗口与安全行程。',fontsize=10,color='#626d75')
b.axis('off');b.set(xlim=(0,10),ylim=(0,6));title(b,'(b) 试验设计与证据产出')
for y,head,body in [(4.7,'核心对照','3级速度 × 3级角度 × R/S/H\n每工况10次，共270次'),(3.3,'机理消融','预紧取消 / 阻尼旁路\n倾转锁止 / 切向约束替换'),(1.9,'有效性判定','配对随机顺序；保留失效\n逐工况报告不确定区间'),(.5,'独立验证','参数标定工况与最终评价工况分开')]:
 b.text(0,y,head,fontweight='bold',color=C[3],fontsize=11);b.text(0,y-.5,body,fontsize=10)
save(f,'06_test_protocol')
# Schedule aligned with the official template, not the former 12-month draft.
f,ax=plt.subplots(figsize=(7.4,3.2));names=['接口与查新','详细结构设计','模型标定与仿真','样机加工装配','台架对照及改进','条件允许的飞行适配','总结与结题'];iv=[(0,3),(1,4),(2,6),(5,4),(7,6),(11,3),(13,3)]
for i,((st,l),name) in enumerate(zip(iv,names)):ax.barh(6-i,l,left=st,height=.48,color=C[i%4],alpha=.9)
ax.set(yticks=range(7),yticklabels=names[::-1],xticks=np.arange(16)+.5,xticklabels=['1','2','3','4','5','6','7','8','9','10','11','12','1','2','3','4'],xlim=(0,16));ax.axvline(12,color='#9da5aa',ls='--');ax.text(6,7,'2027年',ha='center');ax.text(14,7,'2028年',ha='center');ax.set_xlabel('项目月份（2027年1月—2028年4月）');ax.grid(axis='x',alpha=.15);save(f,'07_schedule')
print('Generated scientific figures',len(list(OUT.glob('*.svg'))))

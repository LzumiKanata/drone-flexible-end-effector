from pathlib import Path
import sys,os,json,csv,shutil
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));sys.path.insert(0,str(R));os.environ['MPLCONFIGDIR']=str(R/'mplconfig')
from coupled import A,probe_bounds,kt_band
import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager,FontProperties
fontManager.addfont('/System/Library/Fonts/STHeiti Medium.ttc');plt.rcParams.update({'font.family':[FontProperties(fname='/System/Library/Fonts/STHeiti Medium.ttc').get_name(),'DejaVu Sans'],'font.size':10,'svg.fonttype':'none','pdf.fonttype':42,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False})
O=R/'figures';S=json.loads((R/'results/summary.json').read_text());N=json.loads((R/'results/nonlinear_summary.json').read_text());Q=S['best'];C=['#287b9e','#ba6b2a','#23735c','#59616b']
def read(name):return list(csv.DictReader((R/'results'/f'{name}.csv').open()))
def save(f,stem):
 f.tight_layout(pad=1.3)
 for e in ['svg','pdf','png']:f.savefig(O/(stem+'.'+e),dpi=360,bbox_inches='tight',facecolor='white')
 plt.close(f)
def title(ax,s):ax.set_title(s,loc='left',fontsize=11,pad=10)
for p in (R.parent/'research/figures').iterdir():
 if p.name[:2].isdigit() and p.suffix in ['.png','.pdf','.svg']:shutil.copyfile(p,O/p.name)
# Heterogeneous friction turns the former feasible interval into an empty one.
f,ax=plt.subplots(1,2,figsize=(7.4,3.6));F=np.linspace(3,8,200);lo=np.full_like(F,388.8888889);hi0=(.35*F-.1)/.0033;hi1=(.35*F-.25*1.2-.1)/.0033
ax[0].plot(F,hi0,c=C[3],ls='--',label='忽略探头分流');ax[0].plot(F,hi1,c=C[0],label='探头上界1.2 N');ax[0].plot(F,lo,c=C[1],label='抗扰下界');ax[0].fill_between(F,lo,hi1,where=hi1>=lo,color=C[2],alpha=.15);ax[0].axvline(4.8095238,c=C[3],ls=':',lw=.8);ax[0].set(xlabel='总反力下界 / N',ylabel='名义切向刚度 / (N/m)');ax[0].legend(frameon=False,fontsize=8);title(ax[0],'(a) 异质摩擦下的设计约束')
for i,(name,Fv) in enumerate([('前期P',4.11831),('重新筛选Q',S['normal_bounds'][0])]):
 a,b=kt_band(Fv);ax[1].plot([a,b],[i,i],lw=4,c=C[0] if b>=a else C[1]);ax[1].scatter([a,b],[i,i],c=[C[3],C[0]],s=28)
ax[1].set(yticks=[0,1],yticklabels=['前期P','重新筛选Q'],xlabel='名义切向刚度 / (N/m)',ylim=(-.6,1.6));title(ax[1],'(b) 两方案的保守可行带');save(f,'10_force_budget')
# Offset interval is computed across spring and contact stiffness corners.
f,ax=plt.subplots(1,2,figsize=(7.4,3.6));ks=np.linspace(200,800,101);bs=np.array([probe_bounds(k,*S['normal_bounds']) for k in ks])*1000
ax[0].plot(ks,bs[:,0],c=C[0],label='突出量下界');ax[0].plot(ks,bs[:,1],c=C[1],label='突出量上界');ax[0].fill_between(ks,bs[:,0],bs[:,1],where=bs[:,1]>=bs[:,0],alpha=.15,color=C[2]);ax[0].plot(Q['kq'],Q['gap']*1000,'o',c=C[2]);ax[0].set(xlabel='探头弹簧刚度 / (N/m)',ylabel='名义突出量 / mm',ylim=(0,5));ax[0].legend(frameon=False,fontsize=8);title(ax[0],'(a) 制造误差下的可行突出量')
rr=np.linspace(0,4,300);ax[1].plot(rr,Q['kq']*rr/1000,label='线性探头芯',c=C[0]);ax[1].plot(rr,.98*np.tanh(rr/.25)+.02*rr,label='近恒力目标律',c=C[2]);ax[1].axhspan(.8,1.2,color=C[2],alpha=.1);ax[1].set(xlabel='探头回缩 / mm',ylabel='准静态恢复力 / N');ax[1].legend(frameon=False,fontsize=8);title(ax[1],'(b) 两类被动恢复力目标');save(f,'11_probe_tolerance')
rr=read('four_contact_map');f,ax=plt.subplots(1,2,figsize=(7.4,3.8))
for a,g in zip(ax,['P0','Q']):
 rows=[r for r in rr if r['group']==g];z=np.array([r['feasible']=='True' for r in rows]).reshape(25,51);a.pcolormesh(np.linspace(0,5,51),np.linspace(0,12,25),z,shading='nearest',cmap=matplotlib.colors.ListedColormap(['#eee9e5','#459178']),vmin=0,vmax=1);a.set(xlabel='切向定位误差 / mm',ylabel='姿态误差 / °');title(a,g+'：四接触准静态条件')
save(f,'12_four_contact')
f,axs=plt.subplots(2,2,figsize=(7.4,5.8))
for g,c in [('P0',C[3]),('Q',C[0]),('QF',C[2])]:
 tr=np.load(R/'results'/f'trace_{g}.npz');t=tr['time']*1000;axs[0,0].plot(t,tr['total_force'],c=c,label=g);axs[0,1].plot(t,tr['probe_force'],c=c);axs[1,0].plot(t,tr['pad_force'].min(axis=1),c=c);axs[1,1].plot(t,tr['residual_deg'],c=c)
for a in axs.flat:a.set_xlim(0,160);a.set_xlabel('首次接触后时间 / ms')
for a,y,s in zip(axs.flat,['总反力 / N','探头力 / N','最小单足载荷 / N','残余倾角 / °'],['(a) 总载荷','(b) 探头载荷','(c) 支撑足载荷','(d) 被动对准']):a.set_ylabel(y);title(a,s)
axs[0,0].legend(frameon=False,ncol=3,fontsize=9);axs[0,1].axhspan(.8,1.2,color=C[2],alpha=.1);save(f,'14_coupled_response')
f,ax=plt.subplots(1,2,figsize=(7.4,3.6));rows=read('holdout');rng=np.random.default_rng(22)
for i,g in enumerate(['P0','Q','Q_rigid_probe']):
 rr=[r for r in rows if r['group']==g]
 for a,key in zip(ax,['total_peak','probe_steady']):
  vals=np.array([float(r[key]) for r in rr]);a.scatter(i+rng.uniform(-.18,.18,len(vals)),vals,s=9,alpha=.5,color=C[i]);a.plot([i-.22,i+.22],[np.median(vals)]*2,c=C[i],lw=2.5)
for a in ax:a.set_xticks(range(3),['P0','Q','Q刚探头'])
ax[0].set_ylabel('总反力峰值 / N');ax[1].set_ylabel('末段探头力 / N');ax[1].axhspan(.8,1.2,color=C[2],alpha=.12);title(ax[0],'(a) 120个共同测试场景');title(ax[1],'(b) 探头力与总力分别评价');save(f,'15_holdout')
f,ax=plt.subplots(1,2,figsize=(7.4,3.6));rows=read('boundary_cases')
for g,c in [('P0',C[3]),('Q',C[0]),('QF',C[2])]:
 rr=[r for r in rows if r['group']==g];ax[0].plot(range(1,9),[float(r['static_friction_margin']) for r in rr],'o-',label=g,c=c);ax[1].plot(range(1,9),[float(r['probe_steady']) for r in rr],'o-',c=c)
ax[0].axhline(0,c='#333',lw=.7,ls='--');ax[1].axhspan(.8,1.2,color=C[2],alpha=.12)
for a in ax:a.set_xlabel('预设边界工况编号');a.set_xticks(range(1,9))
ax[0].set_ylabel('末段保守摩擦余量 / N');ax[1].set_ylabel('探头力 / N');ax[0].legend(frameon=False,ncol=3,fontsize=8);title(ax[0],'(a) 随机测试未暴露的边界');title(ax[1],'(b) 同时检查探头窗口');save(f,'16_boundary')
cam=read('cam_pitch_curve');f,ax=plt.subplots(1,2,figsize=(7.4,3.6));rr=np.array([float(r['retraction_mm']) for r in cam]);work=np.array([r['working']=='True' for r in cam])
ax[0].plot([float(r['pitch_x_mm']) for r in cam][100:],[float(r['pitch_y_mm']) for r in cam][100:],c=C[0]);ax[0].set(aspect='equal',xlabel='凸轮节曲线 x / mm',ylabel='凸轮节曲线 y / mm');title(ax[0],'(a) 能量反求的工作节曲线')
ax[1].plot(rr[work],[float(r['pressure_angle_deg']) for r in cam if r['working']=='True'],c=C[2]);ax[1].axhline(30,c=C[1],ls='--',label='本次筛选参考30°');ax[1].set(xlabel='探头回缩 / mm',ylabel='理论压力角 / °');ax[1].legend(frameon=False,fontsize=8);title(ax[1],'(b) 仅工作段：0.5–4.0 mm');save(f,'17_cam_synthesis')
f,ax=plt.subplots(1,2,figsize=(7.4,3.6));rr=read('plateau_holdout');cases=json.loads((R/'results/plateau_scenarios.json').read_text())
for g,c in [('Q',C[0]),('QF',C[2])]:
 rows=[r for r in rr if r['group']==g];x=np.array([cases[int(r['id'])]['gap_error']*1000 for r in rows]);y=np.array([float(r['probe_steady']) for r in rows]);ax[0].scatter(x,y,s=13,label=g,c=c,alpha=.65);ax[1].scatter(x,[float(r['probe_peak']) for r in rows],s=13,c=c,alpha=.65)
for a in ax:a.set_xlabel('安装突出量误差 / mm')
ax[0].axhspan(.8,1.2,color=C[2],alpha=.1);ax[0].set_ylabel('末段探头力 / N');ax[1].set_ylabel('探头瞬态峰值 / N');ax[0].legend(frameon=False);title(ax[0],'(a) 独立96场景：误差扩展至±0.5 mm');title(ax[1],'(b) 近恒力仍不能消除冲击');save(f,'18_plateau_validation')
en=np.load(R/'results/energy_release.npz');f,ax=plt.subplots(1,2,figsize=(7.4,3.4));ax[0].plot(en['time'],en['energy']-en['energy'][-1],c=C[0]);ax[0].set(xlabel='时间 / s',ylabel='相对最终态能量 / J');title(ax[0],'(a) 无外部输入释放算例')
checks=read('solver_checks');ax[1].semilogy(range(1,len(checks)+1),[max(float(r['peak_rel_error']),1e-12) for r in checks],'o',c=C[2]);ax[1].set(xlabel='独立复核工况编号',ylabel='峰值相对差');title(ax[1],'(b) LSODA与Radau交叉复核');save(f,'19_numerical_verification')
print('New scientific figures exported')

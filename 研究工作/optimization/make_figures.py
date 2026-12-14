from pathlib import Path
import sys, os
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'python_deps'))
os.environ['MPLCONFIGDIR']=str(ROOT/'mplconfig')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Ellipse
from matplotlib.font_manager import FontProperties, fontManager
FONT='/System/Library/Fonts/STHeiti Medium.ttc'
fontManager.addfont(FONT)
plt.rcParams.update({'font.family':[FontProperties(fname=FONT).get_name(),'DejaVu Sans'],'font.size':12,'axes.unicode_minus':False,'savefig.facecolor':'white'})
OUT=ROOT/'figures';OUT.mkdir(exist_ok=True)
INK='#17212b';BLUE='#17658c';ORANGE='#bd6518';GREEN='#267452';GRAY='#64717b'
def base():
 f,a=plt.subplots(figsize=(12,7));a.set(xlim=(0,12),ylim=(0,7));a.axis('off');f.subplots_adjust(left=.025,right=.975,top=.97,bottom=.035);return f,a
def txt(a,x,y,t,size=13,**kw):a.text(x,y,t,fontsize=size,color=kw.pop('color',INK),va=kw.pop('va','center'),**kw)
def arrow(a,x,y,dx,dy,c=INK):a.annotate('',xy=(x+dx,y+dy),xytext=(x,y),arrowprops={'arrowstyle':'->','lw':1.5,'color':c})
def box(a,x,y,w,h,label,c=INK):
 a.add_patch(Rectangle((x,y),w,h,facecolor='white',edgecolor=c,lw=1.2));txt(a,x+w/2,y+h/2,label,12,ha='center')
def save(f,name):f.savefig(OUT/(name+'.png'),dpi=220);f.savefig(OUT/(name+'.pdf'));plt.close(f)
def spring(a,x,y1,y2,c=BLUE):
 y=np.linspace(y1,y2,180);xx=x+.09*np.sin(np.linspace(0,18*np.pi,180));a.plot(xx,y,lw=1.4,c=c)
def system(name,detail=False):
 f,a=base();txt(a,.3,6.6,'桥梁壁面接触检测的机械接口与测量关系',18)
 a.add_patch(Rectangle((10.2,1.6),.4,3.6,facecolor='#e1e5e8',edgecolor=GRAY));txt(a,10.4,5.5,'桥梁壁面',13,ha='center')
 a.add_patch(Rectangle((1.2,3.4),2,.65,facecolor='#505c65',edgecolor=INK));txt(a,2.2,3.72,'无人机平台',13,color='white',ha='center')
 for x in [1.1,3.3]:a.add_patch(Ellipse((x,4.3),1.2,.17,fill=False,lw=1.3));a.plot([x,2.2],[4.25,3.9],c=INK)
 a.plot([3.2,4.05],[3.72,3.72],c=INK,lw=2);box(a,4.05,3.05,2.1,1.3,'法向弹簧 / 阻尼\n横向导向 / 叶片',BLUE)
 a.plot([6.15,6.8],[3.72,3.72],c=INK,lw=2);a.add_patch(Circle((6.9,3.72),.13,color=INK));txt(a,6.9,2.65,'有限转角球铰\n与机械限位',12,ha='center')
 a.plot([7.05,8.1],[3.72,3.72],c=INK,lw=2);box(a,8.1,3.32,.65,.8,'力\n计',ORANGE);a.plot([8.75,9.65],[3.72,3.72],c=INK,lw=2);a.add_patch(Rectangle((9.65,3.36),.55,.72,facecolor='#e7eee9',edgecolor=GREEN));txt(a,9.65,2.65,'可更换\n检测头',12,ha='center')
 arrow(a,9.55,4.6,-1.1,0,BLUE);txt(a,8.85,4.9,'接触反力',12,ha='center',color=BLUE)
 arrow(a,3,1.6,6.5,0);txt(a,6.2,1.2,'接近 → 首次接触 → 贴合 → 稳定检测 → 脱离',13,ha='center')
 if detail:
  txt(a,.4,.45,'外部输入：机体位姿与接近速度     测量：力、位移、姿态与统一时间戳',12)
 else:txt(a,.4,.45,'结构关系示意   尺寸与部件比例不用于加工或载荷估算',12,color=GRAY)
 save(f,name)
system('system');system('global',True)
f,a=base();txt(a,.3,6.6,'接触坐标与误差定义',18)
a.add_patch(Rectangle((9,1.1),.5,4.5,facecolor='#e1e5e8',edgecolor=GRAY));a.plot([4,9],[3,3],c=BLUE,lw=2)
box(a,3,2.65,1,.7,'检测头',BLUE);a.plot([4,8.6],[3.7,3.25],c=ORANGE,lw=1.5,ls='--')
arrow(a,9,3,1.35,0);txt(a,10.65,3,'n',16);arrow(a,9,3,0,1.25);txt(a,9.15,4.45,'t',16)
txt(a,8.5,2.55,'C',15);txt(a,1,5.7,'C = {t, b, n}；n 朝向壁面内部，b 垂直图面。',13)
arrow(a,6,3.05,0,.65,ORANGE);txt(a,5.55,3.8,'eₜ',15,color=ORANGE);arrow(a,8.6,2.25,.4,0,BLUE);txt(a,8.25,1.9,'eₙ',15,color=BLUE)
txt(a,1,1.3,'θₑ：检测头法线与壁面法线的夹角\ng：接触前间隙；δ = max(0, −g)：罚模型压入量',14)
txt(a,1,.4,'接触反力的法向分量为 −Fₙ n；间隙与力方向在正文模型中采用同一约定。',12,color=GRAY);save(f,'geometry')
f,(a,b)=plt.subplots(1,2,figsize=(12,7));f.subplots_adjust(left=.075,right=.98,bottom=.2,top=.83,wspace=.32)
x=np.linspace(0,80,401);r=np.deg2rad(x);a.plot(x,3*np.cos(r)**2,label='法向 kₙ/kₛ',c=BLUE,lw=2);a.plot(x,1.5*np.sin(r)**2,label='横向 kₜ/kₛ',c=ORANGE,lw=2,ls='--');a.set(xlabel='支撑角 α / °',ylabel='归一化刚度',xlim=(0,80),ylim=(0,3.2));a.grid(alpha=.2);a.legend(frameon=False);a.set_title('(a) 三斜撑线性平移子模型')
b.bar([0,1],[1500,1800],color=[BLUE,GREEN],width=.55);b.set(xticks=[0,1],xticklabels=['法向目标 kₙ','横向目标 kₜ'],ylabel='刚度 / (N/m)',ylim=(0,2400));b.grid(axis='y',alpha=.2);b.set_title('(b) 平行弹簧与横向约束的初选目标')
for i,v in enumerate([1500,1800]):b.text(i,v+70,str(v),ha='center')
f.text(.075,.94,'方向性刚度模型与待标定目标',fontsize=18)
f.text(.075,.09,'左图：角度增大时 kₙ 降低、kₜ 升高；整体取舍还取决于承载、行程和耦合。',fontsize=12)
f.text(.075,.035,'右图：数值属于设计目标；是否能够独立调节，须由整机刚度矩阵与单元更换实验检验。',fontsize=12,color=GRAY);save(f,'stiffness')
f,a=base();txt(a,.3,6.6,'平行弹簧基线的载荷路径与刚度映射',18)
a.add_patch(Rectangle((.8,5.7),4,.2,facecolor='#d4dce2',edgecolor=INK));a.add_patch(Rectangle((1.15,2.5),3.3,.22,facecolor='white',edgecolor=INK))
for x in [1.5,2.8,4.1]:spring(a,x,2.75,5.65)
a.plot([1,1],[2.8,5.4],c=GREEN,lw=3);a.plot([4.6,4.6],[2.8,5.4],c=GREEN,lw=3);txt(a,.4,4.1,'横向\n约束',11,ha='center',color=GREEN)
a.add_patch(Circle((2.8,2.1),.2,color=INK));a.plot([2.8,2.8],[1,1.9],c=INK,lw=2);box(a,2.3,.6,1,.4,'检测头',ORANGE);arrow(a,2.8,.5,0,-.4,BLUE)
txt(a,5.4,5.5,'支撑变形',14);txt(a,5.4,4.95,'Δlᵢ = sᵢᵀ(u + θ × rᵢ)',15)
txt(a,5.4,4.15,'整机线性刚度',14);txt(a,5.4,3.55,'K_C = Σ Tᵢᵀ(kᵢ sᵢ sᵢᵀ)Tᵢ + K_g + K_h',13)
txt(a,5.4,2.65,'小位移模态降阶',14);txt(a,5.4,2.05,'q = Φx，mₑ = ΦᵀMΦ，kₑ = ΦᵀK_CΦ',13)
txt(a,5.4,1.15,'几何示意与参数模型分开验证；\n连接、间隙和限位须经详细设计闭合。',13,color=GRAY);save(f,'mechanical')
f,a=base();txt(a,.3,6.6,'接触模型与公平对照的实施顺序',18)
box(a,.4,4.2,3.2,1.2,'机构恢复力\n刚度 / 阻尼 / 预紧',BLUE);box(a,4.4,4.2,3.2,1.2,'接触界面\n同材料 / 同接触参数',ORANGE);box(a,8.4,4.2,3.2,1.2,'输出指标\n峰值 / 稳定 / 滑移',GREEN)
arrow(a,3.65,4.8,.7,0);arrow(a,7.65,4.8,.7,0)
txt(a,.5,3.4,'Fₙ = max(0, k_c δᵖ + d_c δᵖ δ̇)；δ = max(0, −g)',17)
txt(a,.5,2.55,'共同条件：质量、检测头、表面、接近速度、压入指令与采样处理。',14)
txt(a,.5,1.7,'组间变量：机构刚度、阻尼与可替换约束；逐项消融核对作用。',14)
txt(a,.5,.7,'原预研曲线的界面与加载条件不同，已移出性能证据；公平对照结果待复算与实测。',12,color=GRAY);save(f,'contact_model')
f,a=base();txt(a,.3,6.6,'接触阶段与可测判据',18)
labels=[('接近','给定速度\n与初始姿态'),('首次接触','峰值力\n与行程余量'),('自适应贴合','姿态收敛\n与偏心反力'),('稳定检测','工作力窗口\n波动与滑移'),('脱离复位','残余位移\n与卡滞检查')]
for i,(title,note) in enumerate(labels):
 x=.3+i*2.4;box(a,x,3.3,2.05,1.3,title,[BLUE,ORANGE,GREEN,BLUE,GRAY][i]);txt(a,x+1.025,2.25,note,13,ha='center');
 if i<4:arrow(a,x+2.08,3.95,.28,0)
txt(a,.4,1,'每一阶段由传感器时间戳与预先冻结的阈值划分；示意图不代表求解所得运动轨迹。',13,color=GRAY);save(f,'sequence')
f,a=base();txt(a,.3,6.6,'台架与基线及消融对照',18)
a.plot([.5,11.5],[1.5,1.5],c=INK,lw=2);box(a,1,1.65,3.5,.7,'可调速平移台',GRAY);box(a,2,2.4,1.5,1.2,'被测末端',BLUE);a.plot([3.5,5.5],[3,3],c=INK,lw=2);box(a,5.5,2.65,.6,.7,'F',ORANGE);a.add_patch(Rectangle((6.3,1.7),.4,3.3,facecolor='#d4dce2',edgecolor=INK));txt(a,6.5,5.4,'可换壁面',13,ha='center');box(a,8.5,3.9,2.5,1,'同步采集\n力 / 位移 / 姿态',GREEN);arrow(a,6.1,3.2,2.3,1.1,GREEN)
txt(a,.5,.9,'基线：刚性 / 单轴弹性 / 复合柔顺；消融：约束单元替换 / 阻尼旁路 / 球铰锁止。',12)
txt(a,.5,.35,'核心矩阵：3级速度 × 3级角度 × 3类末端 × 每工况10次；扩展偏心与粗糙度试验。',12,color=GRAY);save(f,'test_rig')
f,a=base();txt(a,.3,6.6,'项目技术路线与阶段输出',18)
stages=[('任务与查新','检测头与平台\n接口和载荷\n近似方案对照'),('构型设计','候选受力路径\n连接与限位\n可替换约束'),('理论建模','坐标与量纲\n刚度与接触模型\n参数识别方法'),('同条件仿真','固定界面与指令\n扫描参数及误差\n记录失败边界'),('样机与台架','R / S / H 三组\n配对与消融\n逐工况区间'),('集成与结题','台架验证优先\n具备条件后集成\n数据与设计准则')]
for i,(title,body) in enumerate(stages):
 x=.2+i*1.98;box(a,x,3,1.72,2.25,body,[BLUE,BLUE,ORANGE,ORANGE,GREEN,GREEN][i]);txt(a,x+.86,5.65,title,13,ha='center')
 if i<5:arrow(a,x+1.75,4.13,.2,0)
txt(a,.3,2.1,'阶段检查：任务参数明确 → 连接与约束闭合 → 模型单位一致 → 同条件复算 → 重复实测',13)
txt(a,.3,1.25,'未满足当前阶段判据时，回到参数或构型修正；保留异常、失败与版本记录。',13,color=GRAY)
txt(a,.3,.45,'R：刚性；S：单轴弹性；H：复合柔顺。飞行集成以台架结果和实际平台条件为前提。',12,color=GRAY);save(f,'technical_route')
print('生成图件',len(list(OUT.glob('*.png'))))

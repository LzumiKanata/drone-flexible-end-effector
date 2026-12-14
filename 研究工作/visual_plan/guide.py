from pathlib import Path
import sys,os,json,csv
R=Path(__file__).resolve().parents[2]
src=R/'work/research_v3'
out=R/'outputs/模型图表规划'
sys.path.insert(0,str(R/'work/research/python_deps'))
os.environ['MPLCONFIGDIR']=str(src/'mplconfig')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.font_manager import fontManager,FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle,FancyArrowPatch,PathPatch
from matplotlib.path import Path as MP
import numpy as np
from PIL import Image
font='/System/Library/Fonts/STHeiti Medium.ttc'
fontManager.addfont(font)
plt.rcParams.update({'font.family':[FontProperties(fname=font).get_name(),'DejaVu Sans'],'svg.fonttype':'none','pdf.fonttype':42,'axes.unicode_minus':False,'hatch.linewidth':.35})
ink='#193344'; muted='#496477'; teal='#007c76'; amber='#b55916'; light='#dce5e9'
pdf=PdfPages(out/'桥梁接触检测末端_模型与图表规划.pdf')
def txt(x,y,s,sz=11,col=ink,**kw):return f.text(x,y,s,fontsize=sz,color=col,va='top',**kw)
def rule(x,y,xx,yy,col=light):
    f.add_artist(Line2D([x,xx],[y,yy],transform=f.transFigure,color=col,lw=.8))
def start(i,title,subtitle):
    global f
    f=plt.figure(figsize=(11.69,8.27),facecolor='white')
    txt(.055,.955,'桥梁壁面接触检测    /    机械末端设计研究',10,teal)
    txt(.945,.955,f'设计规划     {i:02} / 06',10,muted,ha='right')
    txt(.055,.90,title,23);txt(.056,.83,subtitle,11,muted)
    rule(.055,.78,.945,.78)
def save(stem=None):
    if stem:
        f.savefig(out/(stem+'.svg'))
        f.savefig(out/(stem+'.png'),dpi=155)
    pdf.savefig(f);plt.close(f)
def label(x,y,title,body):
    txt(x,y,title,14,teal);txt(x,y-.050,body,10.3,ink,linespacing=1.52)
def tab(head,rows,widths,ys=.73,rowh=.10,size=10):
    xs=np.r_[.057,.057+np.cumsum(widths)]
    for x,s in zip(xs,head):txt(x,ys,s,11,teal)
    for i,row in enumerate(rows):
        y=ys-.055-i*rowh
        rule(.055,y+.012,.945,y+.012)
        for x,s in zip(xs,row):txt(x,y,s,size,ink,linespacing=1.36)
start(1,'一套基准装配，六种用途不同的模型','用共同的足面、安装面和探头轴线连接各图。模型按要回答的工程问题拆分。')
tab(['模型与成熟度','图中要回答的问题','几何、工具与出图要求'],[
('01  线性总装 · 已有 STEP','法向、切向、倾转和探头伸缩\n分别由哪些零件承担？','CadQuery / Open CASCADE 主装配。Blender 正交三分之四视图\n保留三足接触端，再用局部剖切标出被外壳遮住的探头。'),
('02  探头芯 · 已有分件','突出量从哪里量，回缩时\n哪个面先碰到止挡？','抽取壳体、压簧、杆、活动件和足面基准。输出轴向剖面、\n限位局部图及两极限位置叠图。第3页给出实截面样张。'),
('03  近恒力芯 · 已有理论节曲线','滚子、扭簧和回程机构能否\n在预留空间内实现目标力律？','独立参数装配。先求滚子偏置轮廓，检查根切、轴承间隙、\n回程与反驱，再出剖视。通过前只展示节曲线与压力角。'),
('04  刚性、单轴对照件 · 拟建','看到的力峰差异来自哪个\n机械自由度？','分别建立刚性替代块、单轴弹簧芯，与复合末端共用法兰。\n标出配重位置、探头悬伸与总质心，供台架同条件更换。'),
('05  标定台架 · 拟建','总力与探头力通过哪两个\n独立通道测得？','单独建直线台、可倾壁板、测力底座与探头串联测力件。\n工程图应展示壁板角、法向、传感器方向和可调误差。'),
('06  壁面与安装场景 · 包络待定','接近方向、线缆和平台安装\n空间是否冲突？','平台与桥面仅作占位。检测头型号确认后替换包络，出侧视\n接近图及净空剖面，按实际任务载荷复算。')
],[.24,.27,.38],rowh=.097,size=10)
txt(.057,.075,'图源交付采用 STEP 与零件表、可编辑渲染场景、矢量 PDF / SVG 及带单位的数据表。',10,muted)
save()
start(2,'总装与爆炸视图承担不同的读图任务','两张底图来自同一版84个命名实体的参数装配，由 Blender Cycles 渲染。')
for x,name in [(.055,'cad_assembly'),(.52,'cad_exploded')]:
    a=f.add_axes([x,.285,.42,.47]);a.imshow(Image.open(src/'figures'/(name+'.png')));a.axis('off')
label(.068,.27,'A    总装功能视图','保留法兰安装朝向和真实部件比例。正式图增加从壁面侧观察的\n局部视窗，使中心探头和三足同时可见。')
label(.526,.27,'B    分层与维护视图','沿各模块实际装拆方向错层，用引出线对应物料表。标注\n弹簧、导向与限位关系，爆炸间距仅用于说明装配。')
txt(.065,.095,'渲染约定   浅底、漫射主光、弱轮廓光。固定件用中性灰，运动件用蓝绿，储能件用暖色。透明显示仅用于局部剖切。',10,muted)
save('总装与爆炸视图规划')
start(3,'以足面为基准标注探头突出量','轴向实截面沿 y = 0 取自分件 STEP。左图横纵坐标均为毫米，两个方向使用相同比例。')
a=f.add_axes([.07,.16,.55,.57])
colors={'50':'#c7d7dc','51':'#465965','53':'#cbd5d9','54':'#9baeb6','55':'#b7c6cb','56':'#42a49b','57':'#6ab9b0','58':'#578a8c','59':'#c2ddd9','60':'#ce8f46'}
for key,faces in json.loads((R/'work/visual_plan/section.json').read_text()).items():
    for wires in faces:
        paths=[]
        for points in wires:
            if not points:continue
            pts=np.array(points+[points[0]])
            paths.append(MP(pts,[MP.MOVETO]+[MP.LINETO]*(len(pts)-2)+[MP.CLOSEPOLY]))
        if paths:a.add_patch(PathPatch(MP.make_compound_path(*paths),facecolor=colors[key[:2]],edgecolor=ink,lw=.6,hatch='///' if key[:2] in ('53','55') else None))
a.set(xlim=(-24,27),ylim=(6,37),aspect='equal',xlabel='径向位置 / mm',ylabel='轴向位置 / mm')
a.spines[['top','right']].set_visible(False)
a.axvline(0,color=muted,lw=.7,ls='-.')
for z in (12,9.478):a.plot([-18,0],[z,z],lw=.8,ls='--',color=amber)
a.annotate('',(-15,12),(-15,9.478),arrowprops=dict(arrowstyle='<->',color=amber))
a.text(-22,7.8,'2.522 mm',color=amber,fontsize=9)
label(.65,.70,'图纸功能','阴影线标明固定壳体剖切面。蓝绿色表示活动件，\n橙色小截面来自实际螺旋弹簧。浅色探头为包络。')
label(.65,.48,'下一张图要补什么','以盖帽内端面和活动止挡面为尺寸起点，叠加\n0 mm 与 5 mm 回缩位姿，检查剩余导向长度。')
label(.65,.28,'进入加工图的条件','确认探头型号、配合和限位容差，记录弹簧\n自由长、压并长与安装状态，再标尺寸公差。')
save('探头芯轴向工程剖面')
start(4,'从假设到实测，每次失败都能定位到下一项工作','上排为已有数值工作，下排为拟开展的实物验证。箭头表示决策依赖。')
def box(x,y,title,body):
    f.add_artist(Rectangle((x,y-.11),.245,.11,transform=f.transFigure,edgecolor=light,facecolor='#f4f7f7',lw=1))
    txt(x+.012,y-.018,title,12,teal);txt(x+.012,y-.061,body,9.7)
def arrow(p,q,col=muted):
    f.add_artist(FancyArrowPatch(p,q,transform=f.transFigure,arrowstyle='-|>',mutation_scale=13,lw=1.3,color=col))
for x,t,b in [(.06,'1   确认任务窗口','区分总力、探头力与瞬态上限'),(.378,'2   筛选载荷分配','检查各足载荷、摩擦余量和行程'),(.695,'3   冻结构型与工况','共同输入，对照力律与突出量')]:box(x,.69,t,b)
for x,t,b in [(.695,'4   单元标定','分别测探头力律、内摩擦与回差'),(.378,'5   同条件台架对照','同步记录总力、探头力、位移和倾角'),(.06,'6   核对验收边界','报告成功数、失败类型及测量误差')]:box(x,.43,t,b)
for p,q in [((.305,.635),(.377,.635)),((.623,.635),(.694,.635)),((.818,.576),(.818,.434)),((.694,.375),(.624,.375)),((.377,.375),(.306,.375))]:arrow(p,q)
arrow((.50,.434),(.50,.576),amber);txt(.509,.532,'实测偏离时\n回算可行带',9,amber)
label(.06,.245,'保留两条失败路径','摩擦余量为负时复测界面摩擦与导向阻力，再选预紧和切向刚度。')
txt(.061,.135,'稳定力符合窗口而初触峰值超限时，单独改变接近速度或局部缓冲，复测峰值和测量信号。',11)
save('研究与验证流程')
start(5,'申报书的图序按评审问题组织','采用六组主图。每组有独立输入文件、比较口径与纸面验收要求。')
tab(['图组','数据及推荐画法','图注与质量检查'],[
('1  应用与总体方案','壁面侧视、总装正交视图、局部放大。','注明概念场景和设计模型，图内标出接近法向与探头。'),
('2  结构及接口','STEP 轴向剖视＋极限位姿叠图。','使用同一轴线和足面基准，区分包络、实体与理论轮廓。'),
('3  可行域','总力下界为横轴，切向刚度为纵轴。\n分别画抗扰下界和摩擦上界。','只填充上下界有交集的区域。上下界倒置时标“无解”，\n避免用实心连线误读为正宽度可行带。'),
('4  接触动态','同一时轴并列总力、探头力、最小足力。\n峰值与稳定段分别标记。','探头稳定窗口用浅带。分别标首次接触、峰值和稳定段，\n标明采样及场景编号。'),
('5  装配容差','用两档名义突出量 × 两种力律作配对。\n画同工况连线与稳定力范围。','标出样本数、中心值定义与失败数。瞬态单列，\n不能用稳定力窗口判定峰值是否安全。'),
('6  台架与研究路线','双测力通道示意＋阶段流程图。','同步触发、标定基准、对照件与回退步骤均可追踪。')
],[.20,.355,.335],rowh=.092,size=10.2)
txt(.057,.105,'印刷核验   按正文图宽 143 mm 试印，图内字目标 8–10 pt，颜色与线型双重编码。工程图保留矢量线，照片和渲染图嵌入高分辨率底图。',9.6,muted)
save()
start(6,'固定突出量后，近恒力芯仍能收窄稳定力范围','四组配置使用同一批96个场景。新增192次交叉组合仿真，原有对角组合复用冻结结果。')
rows=list(csv.DictReader((out/'四组配对工况.csv').open(encoding='utf-8-sig')))
for j,g in enumerate([1.2,2.52199860185707]):
    a=f.add_axes([.09+j*.47,.36,.37,.32])
    a.axhspan(.8,1.2,color='#e3efeb')
    groups=[[r for r in rows if r['law']==law and abs(float(r['gap_mm'])-g)<1e-6] for law in ('线性','近恒力')]
    for r,s in zip(*groups):
        assert r['id']==s['id']
        a.plot([0,1],[float(r['steady']),float(s['steady'])],c='#a5b8c0',alpha=.42,lw=.55)
    for i,group in enumerate(groups):
        yy=[float(v['steady']) for v in group]
        a.scatter([i]*len(yy),yy,s=9,color=[amber,teal][i],alpha=.5,zorder=3)
        a.plot([i-.065,i+.065],[np.median(yy)]*2,color=ink,lw=2,zorder=4)
    a.set_title(f'名义突出量  {g:.3f} mm',loc='left',fontsize=13,color=ink,pad=9)
    a.set(xlim=(-.3,1.3),ylim=(.25,1.27),xticks=[0,1],xticklabels=['线性芯','近恒力芯'],ylabel='稳定段平均探头力 / N')
    a.spines[['right','top']].set_visible(False)
txt(.085,.265,'综合判据通过数     0 / 96  →  96 / 96',12)
txt(.555,.265,'综合判据通过数     90 / 96  →  96 / 96',12)
txt(.085,.20,'每条连线连接同一场景，短横线为中位数，浅色带为假设的稳定力窗口 0.8–1.2 N。两种力律共用同一机构和扰动。',10)
txt(.085,.15,'近恒力芯的最大探头瞬态力在两种突出量下分别为 4.57 N、4.60 N。台架需独立测初触峰值并核定探头允许值。',10)
txt(.085,.10,'证据范围   对既有模拟场景的配对消融。突出量仅取两档，安装偏差取 ±0.5 mm，未覆盖实物摩擦回差与制造偏差全域。',9.4,muted)
save('力律与突出量配对研究')
pdf.close()

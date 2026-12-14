from pathlib import Path
from html import escape
import json
import math
import ezdxf
from ezdxf.enums import TextEntityAlignment

WORK=Path(__file__).resolve().parent
ART=WORK/'art'
ART.mkdir(exist_ok=True)
INK='#183345'; BLUE='#426779'; PALE='#EAF3F8'; RULE='#C6D5DD'
ORANGE='#A35B27'; WARM='#FCF0E4'; GRAY='#53656E'
figures={}
UW, UH = 1120, 792


class Plate:
    def __init__(self, number, title, cad=False):
        self.number,self.title,self.cad=number,title,cad
        self.elements=[]
        self.drawing = ezdxf.new('R2013',setup=True) if cad else None
        if cad:
            self.drawing.units=4
            for name,lt,lw in [('VISIBLE','CONTINUOUS',35),('CENTER','CENTER',13),
                               ('HIDDEN','HIDDEN',18),('DIM','CONTINUOUS',13),('SECTION','CONTINUOUS',18),
                               ('TEXT','CONTINUOUS',18),('BORDER','CONTINUOUS',25)]:
                self.drawing.layers.new(name,dxfattribs={'linetype':lt,'lineweight':lw,'color':7})
            self.drawing.styles.new('CN',dxfattribs={'font':'PingFang.ttc'})
            self.drawing.header['$LWDISPLAY']=True
            self.m=self.drawing.modelspace()
        self.rect(32,32,1056,728,fill='white',stroke=RULE,sw=1.2,layer='BORDER')
    def add(self,s):
        self.elements.append(s)
    def point(self,x,y):
        return 0.25*x, 0.25*(UH-y)
    def txt(self,x,y,label,size=18,color=INK,anchor='start',bold=False,layer='TEXT'):
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{650 if bold else 400}">{escape(label)}</text>')
        if self.cad and label:
            align={'start':TextEntityAlignment.LEFT,'middle':TextEntityAlignment.CENTER,'end':TextEntityAlignment.RIGHT}[anchor]
            self.m.add_text(label,dxfattribs={'layer':layer,'style':'CN','height':size*.165}).set_placement(self.point(x,y),align=align)
    def rect(self,x,y,w,h,fill='none',stroke=BLUE,sw=1.6,r=0,layer='VISIBLE'):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        if self.cad and stroke!='none':
            pts=[self.point(x,y),self.point(x+w,y),self.point(x+w,y+h),self.point(x,y+h)]
            self.m.add_lwpolyline(pts,close=True,dxfattribs={'layer':layer})
    def line(self,pts,color=BLUE,sw=1.9,dash=None,arrow=False,layer='VISIBLE'):
        p=' '.join(f'{x},{y}' for x,y in pts)
        suffix=f' stroke-dasharray="{dash}"' if dash else ''
        if arrow:
            suffix+=f' marker-end="url(#{ "arrowW" if color==ORANGE else "arrow" })"'
        self.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{suffix}/>')
        if self.cad:
            self.m.add_lwpolyline([self.point(x,y) for x,y in pts],dxfattribs={'layer':layer})
            if arrow:
                x,y=pts[-1]; a,b=pts[-2]; angle=math.atan2(y-b,x-a)
                angles=[angle+.5,angle-.5]
                points=[self.point(x,y)]+[self.point(x-10*math.cos(t),y-10*math.sin(t)) for t in angles]
                self.m.add_solid(points,dxfattribs={'layer':layer})
    def circle(self,x,y,r,fill='none',stroke=BLUE,sw=2,dash=None,layer='VISIBLE'):
        d=f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        if self.cad and stroke!='none':
            self.m.add_circle(self.point(x,y),r/4,dxfattribs={'layer':layer})
    def panel(self,x,y,w,h,title,subtitle=''):
        self.rect(x,y,w,h,fill='white',stroke=RULE,sw=1.1)
        self.rect(x,y,w,49,fill=PALE,stroke='none')
        self.txt(x+18,y+32,title,20,bold=True)
        if subtitle:self.txt(x+18,y+74,subtitle,15,color=GRAY)
    def card(self,x,y,w,h,head,*body,tone='plain'):
        fill={'plain':'#FFFFFF','blue':PALE,'warm':WARM}[tone]
        color=ORANGE if tone=='warm' else BLUE
        self.rect(x,y,w,h,fill=fill,stroke=color,sw=1.5,r=4)
        self.txt(x+15,y+26,head,19,bold=True)
        for k,row in enumerate(body):
            self.txt(x+15,y+50+k*20,row,15.5)
    def decision(self,x,y,w,h,*lines):
        self.add(f'<polygon points="{x+w/2},{y} {x+w},{y+h/2} {x+w/2},{y+h} {x},{y+h/2}" fill="{PALE}" stroke="{BLUE}" stroke-width="1.6"/>')
        for j,t in enumerate(lines):
            self.txt(x+w/2,y+h/2+(j-(len(lines)-1)/2)*20+5,t,16,anchor='middle',bold=j==0)
    def flow(self,pts,label='',at=None,warm=False,dash=False):
        self.line(pts,ORANGE if warm else BLUE,1.8,'6 6' if dash else None,True)
        if label and at:
            self.txt(*at,label,15,color=ORANGE if warm else INK,anchor='middle',bold=True)
    def strip(self,y,title,detail,warm=False):
        self.rect(57,y,1006,53,fill=WARM if warm else PALE,stroke='none')
        self.txt(73,y+22,title,17,bold=True)
        self.txt(73,y+43,detail,15.2)
    def end(self):
        self.line([(53,694),(1067,694)],RULE,1)
        title=f'图 {self.number}  {self.title}'
        self.txt(560,735,title,23,anchor='middle',bold=True)
        content='\n'.join(self.elements)
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 {UW} {UH}">'
            '<metadata>项目团队</metadata><rect width="1120" height="792" fill="white"/>'
            f'<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7Z" fill="{BLUE}"/></marker>'
            f'<marker id="arrowW" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7Z" fill="{ORANGE}"/></marker></defs>'
            f'<g font-family="PingFang SC,Noto Sans CJK SC,sans-serif">{content}</g></svg>')
        (ART/f'{self.number}.svg').write_text(svg,encoding='utf-8')
        if self.cad:
            self.drawing.saveas(ART/f'{self.number}.dxf')
        figures[self.number]=dict(title=self.title,cad=self.cad)


def feed(p,xs,y,w,steps,pitch=93):
    for i,(head,*body) in enumerate(steps):
        yy=y+i*pitch
        p.card(xs,yy,w,pitch-15,head,*body)
        if i:
            p.flow([(xs+w/2,yy-15),(xs+w/2,yy)])


def array(p,ys,cols,w=242,x=57):
    centers=[]
    for i,(head,*body) in enumerate(cols):
        a=x+i*(w+12)
        p.card(a,ys,w,82,head,*body,tone='blue' if i==0 else 'plain')
        if i:
            p.flow([(a-12,ys+41),(a,ys+41)])
        centers.append(a+w/2)
    return centers


p=Plate('2-1','准被动柔顺末端构型与接触阶段')
p.panel(57,64,1006,365,'形态预配置 → 初触 → 顺应 → 稳持')
for i,(head,detail,inputs) in enumerate([
('接触前预配置','视觉与壁距估计局部法向','调整倾角、跨距、伸出与预紧'),
('低负载建立初触','探头与支足逐步接触','按接触力、行程核对起触'),
('弹簧与阻尼吸收偏差','三支足独立伸缩','双轴被动倾转使端部贴合'),
('稳持与检测','中心检测头承担测量','监视偏载、滑移、离壁与触限'),
]):
    x=72+i*249
    p.card(x,143,224,110,head,detail,inputs,tone='blue' if i%3==0 else 'plain')
    if i:p.flow([(x-25,198),(x,198)])
    p.line([(x+112,253),(x+112,280)],RULE,1.4)
for i in range(4):
    x=180+249*i
    wall_x=x+77
    tilt=(24,14,5,0)[i]
    p.line([(wall_x+tilt,272),(wall_x-tilt,330)],INK,2.4)
    p.line([(x-67,301),(x-10,301)],RULE,1)
    p.rect(x-66,283,18,36,fill=PALE,stroke=BLUE,sw=1.4)
    pad_x=wall_x-(22,9,1,0)[i]
    for y in (282,320):
        pad=pad_x+tilt*(1 if y==282 else -1)*.58
        p.line([(x-48,y),(pad-8,y)],BLUE,1.5)
        p.line([(pad-8,y-4),(pad,y-4),(pad,y+4),(pad-8,y+4)],INK,1.5)
    p.line([(x-48,301),(pad_x-2,301)],ORANGE,2)
    p.circle(pad_x-2,301,2.6,ORANGE,ORANGE,1)
    if i<3:
        p.flow([(x-96,300),(x-74,300)])
p.strip(346,'研究适用范围','壁面倾角 0–15°，曲率半径 0.5–2.0 m。具体可用边界由样机试验确定。')
p.panel(57,453,1006,214,'异常反馈')
p.card(78,528,273,88,'异常识别','卡滞、偏载、足端离壁')
p.card(422,528,273,88,'检查剩余支撑','结合足载荷与滑轨行程',tone='warm')
p.card(765,528,270,88,'分级处置','可恢复则卸载重对准','失去支撑则回撤',tone='warm')
p.flow([(351,572),(422,572)])
p.flow([(695,572),(765,572)])
p.end()


p=Plate('2-3','变曲率壁面的单边接触与柔度耦合')
p.panel(57,64,569,554,'壁面高度不同，各支足独立变形','三支足在同一剖投影上展开示意')
p.line([(99,190),(586,190)],INK,5)
wall=[(82,538),(140,497),(199,463),(260,447),(318,452),(376,474),(435,503),(498,527),(593,565)]
p.add(f'<path d="M 82 538 Q 228 423 319 451 T 593 565" fill="none" stroke="{INK}" stroke-width="4"/>')
p.txt(563,580,'曲面壁板',16)
for i,(x,y) in enumerate([(180,474),(324,454),(467,484)],1):
    p.line([(x,200),(x,241)],INK,2.5)
    p.rect(x-19,242,38,112,stroke=BLUE,fill=PALE)
    zig=[(x,251)]+[(x+(-1)**j*9,262+j*10) for j in range(7)]+[(x,341)]
    p.line(zig,BLUE,1.8)
    p.line([(x,354),(x,y-6)],INK,2.1)
    p.rect(x-20,y-8,40,8,fill=PALE,stroke=INK)
    p.txt(x,221,f'P{i}',18,anchor='middle',bold=True)
    p.txt(x+34,y-21,'间隙' if i==3 else '压缩',16,color=ORANGE if i==3 else INK)
p.line([(466,484),(466,512)],ORANGE,1.4,'5 5',True)
p.panel(649,64,414,554,'活动接触与空间柔度')
feed(p,673,139,363,[
    ('几何输入','局部高度偏差 gᵢ、足点位置 rᵢ'),
    ('相对压缩量','δᵢ = z + rᵢᵀψ − gᵢ'),
    ('单边载荷','fᵢ = kᵢ max(δᵢ, 0)，离壁时为零'),
    ('等效柔度','ΔX = CF，非对角项表示耦合'),
],105)
p.strip(629,'可验证输出','分别核对活跃足数、合力与残余倾角，记录离壁和偏载工况。')
p.end()


p=Plate('2-4','多源感知、接触状态估计与旋翼动力分配')
for x,w,title in [(57,310,'输入与同步'),(405,310,'状态解算'),(753,310,'动力分配')]:
    p.panel(x,65,w,524,title)
for i,(head,body) in enumerate([
 ('中心与三足测力','中心六维力、三足局部载荷'),
 ('位姿与形态','IMU、倾角、滑轨位移和速度'),
 ('多向测距','壁距、局部法向与近壁几何'),
]):
    y=139+106*i
    p.card(77,y,270,91,head,body)
    p.line([(347,y+45),(365,y+45)],BLUE,1.8)
p.line([(365,184),(365,499)],BLUE,1.8)
p.card(77,457,270,91,'统一时基','校验时标、零点、坐标及符号')
p.flow([(365,499),(347,499)])
feed(p,425,139,270,[
 ('剥离测量偏置','w_c = w_m − w_inertial − w_0'),
 ('坐标转换及汇聚','转换至基座并保留各足量'),
 ('联合状态特征','力、矩、倾角、行程、壁距'),
 ('判定稳定裕度','识别偏载、离壁、滑移与触限')
],106)
feed(p,773,139,270,[
 ('构造目标总力矩','姿态、期望接触与近壁修正'),
 ('更新 A(qₘ) 与权重','形态、重心与接触状态'),
 ('带约束优化','推力上下限、变化率、平滑项'),
 ('执行与反馈','重新采集位姿和各足载荷')
],106)
p.flow([(347,519),(385,519),(385,183),(425,183)])
p.flow([(695,499),(735,499),(735,183),(773,183)])
p.flow([(911,559),(911,607),(216,607),(216,559)],'测量反馈',(563,602),dash=True)
p.strip(625,'异常处理','预警时降低接触载荷并恢复姿态。接近饱和时优先保证姿态，视条件卸载重对准或回撤。',True)
p.end()


p=Plate('2-5','多近壁气动扰动与接触闭环')
p.panel(57,63,378,548,'多壁几何输入')
p.line([(112,213),(368,213),(368,483),(112,483)],INK,4)
p.circle(248,344,49,PALE,BLUE,2)
p.line([(187,344),(309,344)],INK,2.4)
for pts,key,l in [([(248,292),(248,216)],'h_c',(270,262)),
                  ([(248,397),(248,478)],'h_g',(269,450)),
                  ([(299,344),(366,344)],'h_w',(333,325))]:
    p.flow(pts)
    p.txt(*l,key,17)
p.txt(78,130,'地面、侧墙、顶棚或角点交互',16)
p.txt(78,535,'输入壁距和机体姿态',18,bold=True)
p.txt(78,562,'距离可按桨半径 R 归一化。',16)
p.panel(463,63,600,548,'气动前馈与稳定接触')
feed(p,487,136,550,[
 ('近壁修正模型','识别各旋翼的推力、反扭矩及桨毂力矩变化'),
 ('更新前馈与分配矩阵','壁距、姿态、末端形态与残差观测共同输入'),
 ('联立姿态与接触任务','限制推力、变化率、倾角、力峰及滑轨行程'),
 ('接触响应回传','足端载荷、摩擦、倾角、行程和推力裕度反馈'),
],113)
p.flow([(435,340),(487,340)])
p.strip(625,'稳定裕度管理','正常时稳持检测。预警时卸载并恢复姿态，危险时回撤。短暂测量失效时按异常工况处理。',True)
p.end()


p=Plate('4-2','柔顺末端参数化设计、校核与标定回填路线')
p.card(221,62,674,80,'输入：桥侧面、曲面与箱梁内壁','壁面倾角、曲率、高差、探头包络及力与行程需求',tone='blue')
for x,head,rows in [
(57,'接触与柔度模型',[('接触载荷求解','式 (4.1)–(4.3)，三足及中心头'),('形态参数扫查','跨距、预紧、倾角与局部高差'),('刚度矩阵','式 (4.4)，随 qₘ 变化')]),
(405,'结构与材料',[('参数化 CAD','独立伸缩支足、双轴倾转'),('有限元与材料对照','检查应力、变形、比刚度与耗能'),('轻量化与加工','冻结结构尺寸与记录版本')]),
(753,'单元标定与回填',[('单模块与整机样机','核查装配、行程和传感器就位'),('刚度与回差标定','同时记录预紧保持与三足分流'),('实测参数回填','代回式 (4.1)–(4.4)')]),
]:
    p.panel(x,171,310,374,head)
    feed(p,x+18,242,274,rows,94)
    p.flow([(558,142),(558,154),(x+155,154),(x+155,171)])
    p.flow([(x+155,524),(x+155,561),(527,561),(527,574)])
p.decision(370,574,314,109,'模型与标定','达到预定误差要求？')
p.card(751,580,286,89,'修正并复核','更新参数、尺寸或传感器位置',tone='warm')
p.flow([(684,629),(751,629)],'否',(717,618),True)
p.flow([(1037,624),(1051,624),(1051,556),(907,556),(907,527)],warm=True,dash=True)
p.card(68,581,233,90,'输出配置规则','模块数量、跨距和接触垫',tone='blue')
p.flow([(370,628),(301,628)],'是',(337,616))
p.end()


p=Plate('4-4','多点力坐标统一、状态识别与受约束动力分配')
p.panel(57,63,1006,292,'测量校正与状态重建')
array(p,151,[
('统一坐标与时基','各传感器至末端基座','校准重力、零点与装偏'),
('转换与汇聚','式 (4.5)–(4.6)','Jᵢᵀ 汇聚合力与合力矩'),
('构建状态特征','rᵢ、Sμ 及 z_c','式 (4.7)–(4.8)'),
('识别状态','阈值、持续时间、滞回','软接触、稳持或异常'),
],242)
p.strip(273,'可核对的信号','中心探头及三足局部力、倾角、位移与壁距。偏载和滑移按不同指标识别。')
p.panel(57,378,1006,260,'约束分配与闭环验证')
array(p,464,[
('目标合力与力矩','姿态＋接触＋气动','式 (4.9)'),
('构造优化问题','A(qₘ)、状态权重 W','推力及变化率约束'),
('求解并执行','式 (4.10)–(4.11)','接近饱和优先姿态'),
('仿真 → 半实物','接传感器及旋翼模型','记录各旋翼指令与残差'),
],242)
p.flow([(934,546),(934,604),(164,604),(164,547)],'记录误差，回填形态和状态参数',(555,596),dash=True)
p.end()


p=Plate('4-5','近壁模型辨识、补偿与分级接触处置')
p.panel(57,64,1006,216,'模型辨识与前馈')
array(p,136,[
('自由空间基准','推力 Tᵢ₀ 与姿态'),
('设置近壁输入','h_g/R、h_w/R、h_c/R'),
('辨识并复核','台架、CFD 或代理模型'),
('状态相关前馈','推力修正＋残差观测'),
],242)
p.txt(73,253,'同条件比较补偿开关及固定／受约束分配。',17)
p.panel(57,309,1006,345,'裕度判定与处置')
p.card(74,389,245,95,'综合稳定裕度','Mₛ 取五项裕度中的最小值','可按式 (4.14) 引入屏障条件')
p.decision(348,376,303,123,'Mₛ 低于','预警阈值？')
p.flow([(319,437),(348,437)])
p.card(771,388,263,77,'稳定接触','稳持检测并持续评估',tone='blue')
p.flow([(651,437),(771,437)],'否',(710,425))
p.decision(348,517,303,123,'Mₛ 低于','安全阈值？')
p.flow([(500,499),(500,517)],'是',(519,515))
p.card(771,539,264,87,'预警或卸载重对准','减小接触载荷，恢复姿态','条件受控后再加载',tone='warm')
p.flow([(651,579),(771,579)],'否',(711,568),True)
p.card(75,540,242,76,'卸载并紧急回撤','记录触限、滑移或推力饱和',tone='warm')
p.flow([(348,578),(317,578)],'是',(332,566),True)
p.end()


p=Plate('4-6','系统集成、核心试验矩阵与结果回填')
p.panel(57,61,1006,209,'安装、标定与共用时基')
array(p,136,[
('机械与电气集成','量程、安装刚度、重心'),
('多通道静态标定','双力、倾角、滑轨位移'),
('低速 → 动态接触','时标、幅值与同步核对'),
('冻结对照输入','固定壁板、配置与编号'),
],242)
p.panel(57,292,492,352,'核心对照与消融')
for i,(x,head,sub) in enumerate([(77,'接近速度 V','3级'),(228,'壁面姿态 Θ','3级'),(379,'末端类型 K','3类')]):
    p.card(x,367,143,74,head,sub,tone='blue')
p.card(77,462,452,77,'27 种组合 × 10 次 = 270 次','核心设计次数，逐次登记失效与复测。')
p.card(77,560,452,66,'专项工况','预紧、锁止、单足失效、补偿关闭与分配旁路',tone='warm')
p.panel(570,292,493,352,'评价、复核与结果回填')
feed(p,590,365,452,[
 ('评价接触与姿态','峰值、稳持误差、倾角、漂移、足载荷'),
 ('补查失效与余量','接触丢失、推力余量、重复与配对差异'),
 ('回填并完成二轮迭代','接触参数、气动修正、控制分配与结构'),
],87)
p.flow([(549,503),(590,503)])
p.flow([(1042,583),(1050,583),(1050,275),(932,275),(932,218)],warm=True,dash=True)
p.end()

def label_leader(p,points,n):
    p.line(points,BLUE,1.3,layer='DIM')
    x,y=points[-1]
    p.circle(x,y,12,'white',BLUE,1.3,layer='DIM')
    p.txt(x,y+5,str(n),14,anchor='middle',bold=True)

def cad_footer(p,labels,scope):
    for i,label in enumerate(labels):
        p.txt(64+((i%2)*379),583+(i//2)*26,label,15)
    p.rect(54,555,748,119,stroke=INK,sw=1.25,layer='BORDER')
    p.rect(816,555,250,119,stroke=INK,sw=1.25,layer='BORDER')
    p.line([(816,592),(1066,592)],INK,1.2,layer='BORDER')
    p.line([(816,631),(1066,631)],INK,1.2,layer='BORDER')
    p.txt(830,580,scope,16,bold=True)
    p.txt(830,617,'用途  结构关系示意',15)
    p.txt(830,656,'比例  NTS／尺寸待定',15)

def centerline(p,pts):
    p.line(pts,GRAY,1.1,'14 4 2 4',layer='CENTER')

def hiddenline(p,pts):
    p.line(pts,GRAY,1.3,'7 5',layer='HIDDEN')

def hatch_rect(p,x,y,w,h):
    p.rect(x,y,w,h,stroke=INK,sw=2)
    for delta in range(-h,w,12):
        l=max(0,-delta);r=min(h,w-delta)
        if l<r:p.line([(x+delta+l,y+h-l),(x+delta+r,y+h-r)],GRAY,.8,layer='SECTION')

def spring(p,x,y,span,amplitude):
    p.line([(x,y)]+[(x+(-1)**i*amplitude,y+span*(i+1)/10) for i in range(9)]+[(x,y+span)],INK,1.7)

def dim(p,x1,y1,x2,y2,label,vertical=False):
    a,b=(x1,y1),(x2,y2)
    if vertical:
        p.txt(x1+11,(y1+y2)/2+3,label,17)
    else:
        p.txt((x1+x2)/2,y1-7,label,17,anchor='middle')
    m=((x1+x2)/2,(y1+y2)/2)
    p.line([m,a],BLUE,1.1,arrow=True,layer='DIM')
    p.line([m,b],BLUE,1.1,arrow=True,layer='DIM')


p=Plate('2-2','三支足柔顺末端端视与双轴倾转构型',True)
p.txt(276,72,'端视',20,anchor='middle',bold=True)
cx,cy=293,306
p.circle(cx,cy,151,stroke=INK,sw=2.6)
p.circle(cx,cy,123,stroke=GRAY,sw=1.2,dash='12 4 2 4',layer='CENTER')
p.circle(cx,cy,38,stroke=INK,sw=2.2)
p.circle(cx,cy,26,stroke=BLUE,sw=1.6)
centerline(p,[(cx-180,cy),(cx+181,cy)])
centerline(p,[(cx,cy-177),(cx,cy+177)])
for i,theta in enumerate((-90,30,150)):
    x,y=cx+123*math.cos(math.radians(theta)),cy+123*math.sin(math.radians(theta))
    p.circle(x,y,24,stroke=INK,sw=2)
    p.circle(x,y,16,stroke=GRAY,sw=1.1,dash='6 4',layer='HIDDEN')
    p.txt(x+26,y-11,f'P{i+1}',16,bold=True)
label_leader(p,[(cx-25,cy-9),(125,241),(86,241)],1)
label_leader(p,[(cx+124,cy+65),(446,411),(476,411)],2)
p.line([(cx,cy),(cx+86,cy-86)],BLUE,1.3,arrow=True,layer='DIM')
p.txt(cx+53,cy-61,'r_f',18)
p.txt(797,72,'三独立支足装配轴测',20,anchor='middle',bold=True)
projection=json.loads((WORK/'new_topology_projection.json').read_text())
points=[point for path in projection for point in path]
x1,x2=min(x for x,y in points),max(x for x,y in points)
y1,y2=min(y for x,y in points),max(y for x,y in points)
scale=min(470/(x2-x1),409/(y2-y1))
for path in projection:
    p.line([(798+(x-(x1+x2)/2)*scale,300+(y-(y1+y2)/2)*scale) for x,y in path],
           INK,1.45,layer='VISIBLE')
p.txt(797,519,'中心头与独立支足共用倾转承载架。',15,anchor='middle',color=GRAY)
cad_footer(p,['① 独立中心检测头','② 三支足周向布置','双轴被动倾转机构位于上板与足环之间','每个支足含导向、阻尼与低行程微调单元','r_f  足环跨距的半径参数','足端与中心头相对位置待定'],'末端总成')
p.end()


p=Plate('4-3','单支足伸缩导向与弹簧阻尼支路剖视',True)
p.txt(406,67,'A–A 轴向剖视',20,anchor='middle',bold=True)
p.txt(863,66,'导向及限位关系',19,anchor='middle',bold=True)
centerline(p,[(407,90),(407,510)])
hatch_rect(p,301,130,214,38)
for x in (301,485):hatch_rect(p,x,168,30,192)
hatch_rect(p,331,335,46,25);hatch_rect(p,438,335,47,25)
hatch_rect(p,377,220,61,25)
p.rect(392,244,31,175,stroke=INK,sw=2.4)
p.rect(381,360,51,18,stroke=INK,sw=2.3)
p.rect(324,183,30,25,stroke=INK,sw=2)
p.rect(470,183,23,25,stroke=INK,sw=2)
spring(p,355,176,52,11);spring(p,460,176,52,11)
p.rect(343,263,19,65,stroke=BLUE,sw=1.8)
p.line([(352,265),(352,245),(392,245)],BLUE,1.8)
p.line([(352,328),(352,350)],BLUE,1.8)
p.rect(503,260,36,67,stroke=BLUE,sw=1.65)
p.line([(521,327),(521,373),(433,373)],BLUE,1.7,layer='VISIBLE')
p.line([(512,337),(530,346),(512,353),(530,362)],BLUE,1.1)
label_leader(p,[(536,280),(573,302),(605,302)],7)
p.rect(380,419,55,22,stroke=INK,sw=2)
p.rect(361,441,93,24,stroke=INK,sw=2)
hatch_rect(p,357,465,102,19)
p.line([(433,430),(551,430),(551,388)],BLUE,1.2,'5 4',layer='HIDDEN')
label_leader(p,[(302,152),(209,130),(185,130)],1)
label_leader(p,[(450,201),(531,211),(579,211)],2)
label_leader(p,[(346,289),(236,278),(185,278)],3)
label_leader(p,[(386,369),(279,378),(211,378)],4)
label_leader(p,[(438,429),(527,442),(579,442)],5)
label_leader(p,[(458,476),(559,498),(603,498)],6)
p.line([(477,247),(610,247)],GRAY,1.1,layer='DIM')
p.line([(478,360),(610,360)],GRAY,1.1,layer='DIM')
dim(p,597,250,597,358,'s_max',True)
x,y=857,277
p.circle(x,y,105,stroke=INK,sw=2)
p.circle(x,y,81,stroke=GRAY,sw=1.2,dash='7 5',layer='HIDDEN')
p.circle(x,y,24,stroke=INK,sw=2.3)
centerline(p,[(x-132,y),(x+132,y)])
centerline(p,[(x,y-132),(x,y+132)])
p.circle(x-50,y,13,stroke=BLUE,sw=1.9)
p.circle(x+50,y,13,stroke=BLUE,sw=1.9)
p.line([(x-24,422),(x-24,455)],GRAY,1,layer='DIM')
p.line([(x+24,422),(x+24,455)],GRAY,1,layer='DIM')
dim(p,x-24,440,x+24,440,'⌀d_g')
p.txt(x-130,y-12,'A',15);p.txt(x+124,y-12,'A',15)
p.txt(x,482,'s_max、d_g 与预紧调节范围待确定。',15,anchor='middle',color=GRAY)
cad_footer(p,['① 模块壳体与固定端','② 预紧弹簧','③ 并联阻尼支路','④ 伸缩导向与限位','⑤ 足端力与位移接口','⑥ 可换接触垫','⑦ 低行程主动微调接口'],'单支足模块')
p.end()


p=Plate('4-7','台架机械布置、测点与同步采集',True)
p.txt(73,71,'台架侧视',20,bold=True)
base_y=382
p.line([(80,base_y),(1035,base_y)],INK,3.5)
p.rect(106,341,712,22,stroke=INK,sw=2.2)
p.rect(121,307,341,29,stroke=INK,sw=2.3)
p.circle(152,323,8,stroke=INK);p.circle(430,323,8,stroke=INK)
p.rect(256,163,179,143,stroke=INK,sw=2.1)
p.rect(435,201,41,74,stroke=INK,sw=2.1)
p.rect(476,213,35,55,stroke=INK,sw=2.1)
p.rect(511,149,40,180,stroke=INK,sw=2)
p.rect(552,178,178,126,stroke=INK,sw=2)
p.rect(730,213,45,56,stroke=INK,sw=2)
p.rect(775,225,38,31,stroke=INK,sw=2)
for y in (173,294):
    p.line([(551,y),(706,y),(734,y),(816,y)],INK,2.1)
    p.rect(816,y-9,22,18,stroke=INK,sw=2)
hatch_rect(p,843,104,24,238)
p.line([(867,328),(960,378),(867,378),(867,328)],INK,2.1)
centerline(p,[(230,241),(912,241)])
p.line([(285,114),(421,114)],BLUE,1.4,arrow=True,layer='DIM')
p.txt(291,102,'进给方向 xₙ',16)
label_leader(p,[(176,329),(153,280),(121,280)],1)
label_leader(p,[(451,201),(446,171),(444,154)],2)
label_leader(p,[(607,179),(631,127),(689,127)],3)
label_leader(p,[(750,215),(734,187),(734,143)],4)
label_leader(p,[(851,125),(900,115),(945,115)],5)
label_leader(p,[(826,304),(792,329),(767,329)],6)
p.txt(71,426,'同一硬件触发与时标',18,bold=True)
for i,(head,sub) in enumerate([
    ('总力与探头力','同步记录'),
    ('滑轨位移与倾角','对齐参考系'),
    ('足端与壁面距离','按器件条件配置'),
    ('原始波形与编号','保存校准和异常时刻'),
]):
    x=63+i*251
    p.card(x,450,238,70,head,sub)
    if i:p.flow([(x-13,485),(x,485)])
cad_footer(p,['① 进给台与直线导向','② 末端总力测点 N','③ 可换柔顺末端','④ 中心探头独立测点 Q','⑤ 可更换或可调壁板','⑥ 支足及接触状态观测'],'台架安装图')
p.end()

(ART/'索引.json').write_text(json.dumps(dict(sorted(figures.items())),ensure_ascii=False,indent=2),encoding='utf-8')

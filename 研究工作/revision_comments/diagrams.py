"""Editable draw.io engineering diagrams. Rendering is performed by draw.io Desktop."""
from pathlib import Path
from xml.etree import ElementTree as E
import json,html,re
R=Path(__file__).resolve().parent;O=R/'figures'
BLACK='#222222';BLUE=BLACK;TEAL=BLACK;ORANGE=BLACK
class Diagram:
 def __init__(self,name,w=1040,h=650):
  self.name=name;self.n=1;self.doc=E.Element('mxfile',host='Electron',agent='draw.io 32.8.0',version='32.8.0')
  dia=E.SubElement(self.doc,'diagram',name=name,id=name);model=E.SubElement(dia,'mxGraphModel',dx=str(w),dy=str(h),grid='1',gridSize='10',page='1',pageWidth=str(w),pageHeight=str(h),math='0',background='#FFFFFF');self.root=E.SubElement(model,'root');E.SubElement(self.root,'mxCell',id='0');E.SubElement(self.root,'mxCell',id='1',parent='0')
 def node(self,text,x,y,w,h,kind='box',fill='#FFFFFF',color=BLACK,size=22,bold=False):
  self.n+=1;ident='c'+str(self.n)
  text=html.escape(text).replace('\n','<br>');text=re.sub(r'([A-Za-zμψ])_([A-Za-z0-9]+)',r'\1<sub>\2</sub>',text)
  shapes={'box':'rounded=0;','round':'rounded=1;arcSize=16;','decision':'rhombus;','doc':'shape=document;','circle':'ellipse;','text':'text;strokeColor=none;fillColor=none;'}
  style=shapes[kind]+f'whiteSpace=wrap;html=1;align=center;verticalAlign=middle;fontFamily=Arial;fontSize={size};fontColor={BLACK};strokeColor={color};strokeWidth=2;fillColor={fill};spacing=8;fontStyle={1 if bold else 0};'
  if kind=='text':style+='strokeColor=none;fillColor=none;'
  cell=E.SubElement(self.root,'mxCell',id=ident,value=text,style=style,vertex='1',parent='1');E.SubElement(cell,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),attrib={'as':'geometry'});return ident
 def edge(self,a,b,text='',points=None,dashed=False,sa='right',sb='left',color=BLACK,arrow=True):
  anchors={'right':(1,.5),'left':(0,.5),'top':(.5,0),'bottom':(.5,1)};aa,bb=anchors[sa],anchors[sb];self.n+=1
  style=f'edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;endArrow={"block" if arrow else "none"};endFill=1;strokeWidth=2;strokeColor={color};fontFamily=Arial;fontSize=19;fontColor={BLACK};labelBackgroundColor=#FFFFFF;exitX={aa[0]};exitY={aa[1]};entryX={bb[0]};entryY={bb[1]};dashed={1 if dashed else 0};'
  c=E.SubElement(self.root,'mxCell',id='c'+str(self.n),value=text,style=style,edge='1',parent='1',source=a,target=b);g=E.SubElement(c,'mxGeometry',relative='1',attrib={'as':'geometry'})
  if points:
   arr=E.SubElement(g,'Array',attrib={'as':'points'})
   for x,y in points:E.SubElement(arr,'mxPoint',x=str(x),y=str(y))
 def save(self):
  p=O/(self.name+'.drawio');E.indent(self.doc);E.ElementTree(self.doc).write(p,encoding='utf-8',xml_declaration=True)

# Physical force paths, not an algorithm pretending to be a mechanical model.
d=Diagram('09_load_path',1040,670)
d.node('(a) 法向载荷分流：支撑足与检测探头并联',15,10,1005,42,kind='text',size=25,bold=True)
inp=d.node('法向缓冲输出\n总载荷 N',20,180,180,110,fill='#F2F2F2',color=BLUE)
j=d.node('',240,220,22,22,kind='circle',fill=BLACK)
feet=d.node('三足支撑支路\nf₁ + f₂ + f₃ = N − Q',330,95,300,110,fill='#F2F2F2',color=TEAL)
probe=d.node('探头支路\n恢复力 → 检测力 Q',330,310,300,110,fill='#F2F2F2',color=ORANGE)
cf=d.node('足端摩擦容量\nC_f = μ_f (N − Q)',725,95,285,110,fill='#FFFFFF',color=TEAL)
cq=d.node('探头摩擦容量\nC_q = μ_q Q',725,310,285,110,fill='#FFFFFF',color=ORANGE)
d.edge(inp,j,arrow=False);d.edge(j,feet,points=[(285,231),(285,150)]);d.edge(j,probe,points=[(285,231),(285,365)])
d.edge(feet,cf);d.edge(probe,cq)
out=d.node('总容量 C = C_f + C_q\nμ_q < μ_f 时，提高 Q 会占用支撑摩擦预算',330,500,680,100,fill='#F2F2F2',bold=True)
d.edge(cf,out,points=[(1030,150),(1030,550)],sa='right',sb='right')
d.edge(cq,out,points=[(680,365),(680,465)],sa='left',sb='top')
d.node('名义计算例（非实测）\nN = 6.523 N；Q = 0.979 N\n三足合力 = 5.544 N\nμ_f = 0.35，μ_q = 0.10',10,435,295,185,kind='text',size=21)
d.save()

d=Diagram('13_dof_model',1120,650)
d.node('(a) 七坐标机械连接与接触支路',10,5,1100,45,kind='text',size=25,bold=True)
nodes=[]
for x,label in [(15,'平台\nz_b'),(240,'法向载体\nz'),(465,'双切向滑台\nu_x，u_y'),(690,'双轴倾转\nψ_x，ψ_y'),(915,'独立探头\nz_p')]:nodes.append(d.node(label,x,95,190,95,fill='#F2F2F2',color=BLUE))
for a,b in zip(nodes,nodes[1:]):d.edge(a,b,arrow=False)
foot=d.node('三足接触\nf₁，f₂，f₃；t_f',670,260,215,95,fill='#F2F2F2',color=TEAL)
probe=d.node('探头接触\nQ；t_q',920,260,190,95,fill='#F2F2F2',color=ORANGE)
d.edge(nodes[3],foot,sa='bottom',sb='top',arrow=False);d.edge(nodes[4],probe,sa='bottom',sb='top',arrow=False)
d.node('线段表示机械连接；接触力由同一几何雅可比映射。\n转角按局部平面位移梯度定义，非完整飞行模型。',15,255,615,100,kind='text',size=21)
d.node('(b) 速度—广义力共用映射，保持功率一致',10,395,1100,42,kind='text',size=25,bold=True)
qdot=d.node('广义速度 q̇',20,475,200,75,fill='#F2F2F2',color=BLUE)
jac=d.node('接触雅可比 J(q)\nv_c = J(q) q̇',300,455,300,115)
vel=d.node('接触速度 v_c',685,475,200,75,fill='#F2F2F2',color=TEAL)
d.edge(qdot,jac);d.edge(jac,vel)
d.node('接触力 f_c → Q_c = J(q)ᵀ f_c\nf_cᵀv_c = Q_cᵀq̇',305,585,575,60,kind='text',size=23)
d.save()

d=Diagram('workflow',1100,850)
for x,text,col in [(10,'I  任务与结构设计',BLUE),(380,'II  建模与参数冻结',TEAL),(750,'III  标定与台架验证',ORANGE)]:
 d.node(text,x,5,340,55,fill='#F2F2F2',color=col,size=23,bold=True)
input_=d.node('任务窗口与接口参数\n总力／探头力／峰值／尺寸',25,90,310,110,kind='doc')
design=d.node('分流结构与参数化CAD\n支撑、探头、弹簧、限位',25,230,310,90,fill='#F2F2F2',color=BLUE)
geo=d.node('几何与行程\n是否可行？',80,365,200,115,kind='decision')
frozen=d.node('输出候选结构\n记录不可行方案及原因',25,555,310,85)
d.edge(input_,design,sa='bottom',sb='top');d.edge(design,geo,sa='bottom',sb='top');d.edge(geo,frozen,'是',sa='bottom',sb='top')
d.edge(geo,design,'否',points=[(5,423),(5,275)],sa='left',sb='left',dashed=True)
model=d.node('一致的运动与载荷映射\n质量、惯量、重力及摩擦',395,90,310,90)
screen=d.node('同编号工况配对筛选\n力窗、峰值、滑移、行程',395,230,310,90,fill='#F2F2F2',color=TEAL)
judge=d.node('约束与独立\n复核通过？',450,365,200,115,kind='decision')
freeze=d.node('冻结参数与场景集\n保留失败记录及适用范围',395,555,310,85)
d.edge(model,screen,sa='bottom',sb='top');d.edge(screen,judge,sa='bottom',sb='top');d.edge(judge,freeze,'是',sa='bottom',sb='top')
d.edge(judge,screen,'否',points=[(375,423),(375,275)],sa='left',sb='left',dashed=True)
cal=d.node('单元标定与传感器校准\n双向力律、回差、同步',765,90,310,90)
bench=d.node('台架同条件对照\n总力、探头力、位移与倾角',765,230,310,90,fill='#F2F2F2',color=ORANGE)
test=d.node('测量与模型\n是否相符？',820,365,200,115,kind='decision')
deliver=d.node('形成验收证据\n设计窗口、样机及原始数据',765,555,310,85)
d.edge(cal,bench,sa='bottom',sb='top');d.edge(bench,test,sa='bottom',sb='top');d.edge(test,deliver,'是',sa='bottom',sb='top')
d.edge(test,cal,'否',points=[(1095,423),(1095,135)],sa='right',sb='right',dashed=True)
d.edge(frozen,model,'',points=[(355,598),(355,135)])
d.edge(freeze,cal,'',points=[(725,598),(725,135)])
d.node('适配门槛：真实探头峰值与平台能力确认后，另行开展飞行验证。',25,720,1050,65,fill='#F2F2F2',size=22)
d.node('实线：任务推进；虚线：未通过后的反馈修正。台架和飞行试验均为拟实施内容。',15,800,1070,40,kind='text',size=19)
d.save()

# Additional physical schematic with native spring and dashpot linework.
def wire(d,points,color=BLACK):
 d.n+=1;c=E.SubElement(d.root,'mxCell',id='c'+str(d.n),style=f'edgeStyle=none;endArrow=none;strokeWidth=2;strokeColor={color};',edge='1',parent='1');g=E.SubElement(c,'mxGeometry',relative='1',attrib={'as':'geometry'})
 E.SubElement(g,'mxPoint',x=str(points[0][0]),y=str(points[0][1]),attrib={'as':'sourcePoint'});E.SubElement(g,'mxPoint',x=str(points[-1][0]),y=str(points[-1][1]),attrib={'as':'targetPoint'});a=E.SubElement(g,'Array',attrib={'as':'points'})
 for x,y in points[1:-1]:E.SubElement(a,'mxPoint',x=str(x),y=str(y))
def spring(d,x1,x2,y):
 pts=[(x1,y),(x1+20,y)];span=x2-x1-40
 for i in range(1,10):pts.append((x1+20+span*i/10,y+(-12 if i%2 else 12)))
 pts.extend([(x2-20,y),(x2,y)]);wire(d,pts)
d=Diagram('mechanical_principle',1100,660)
d.node('法向等效机械原理：预紧缓冲与两条并联接触支路',10,5,1080,50,kind='text',size=25,bold=True)
# Platform support.
wire(d,[(40,100),(40,450)])
for y in range(100,450,25):wire(d,[(20,y+15),(40,y)])
d.node('平台 z_b',5,75,145,35,kind='text',size=21)
wire(d,[(40,200),(90,200)]);spring(d,90,300,200);wire(d,[(300,200),(355,200),(355,310),(400,310)])
d.node('预紧 F₀ 与 k_n',80,135,235,45,kind='text',size=22)
# Viscous damper in parallel.
wire(d,[(40,360),(140,360)]);wire(d,[(140,340),(140,380),(240,380)]);wire(d,[(140,340),(240,340)])
wire(d,[(205,345),(205,375)]);wire(d,[(205,360),(355,360),(355,310)])
d.node('阻尼 c_n',125,390,210,42,kind='text',size=22)
carrier=d.node('载体\nz',400,245,145,130,fill='#F2F2F2',color=BLUE)
wire(d,[(545,310),(585,310),(585,160),(635,160)]);spring(d,635,890,160);wire(d,[(890,160),(1040,160)])
d.node('三足接触弹性 k_i\nf_i ≥ 0，Σf_i = N − Q',620,80,395,60,kind='text',size=22)
wire(d,[(585,310),(585,420),(620,420)]);spring(d,620,800,420)
tip=d.node('探头\nz_p',820,375,130,90,fill='#F2F2F2',color=ORANGE)
wire(d,[(800,420),(820,420)]);wire(d,[(950,420),(1040,420)])
d.node('探头恢复元件 F_q(r)\n线性芯／凸轮芯',585,455,280,75,kind='text',size=21)
d.node('检测力 Q',910,325,145,45,kind='text',size=22)
wire(d,[(1040,80),(1040,490)])
for y in range(80,490,25):wire(d,[(1040,y),(1060,y+15)])
d.node('壁面',960,510,140,40,kind='text',size=21)
d.node('法向增量行程 12 mm；探头独立回缩：线性 5 mm，凸轮候选 4 mm。\n双切向与双倾转位于载体—接触端之间，见七坐标连接图；图中弹簧符号表示等效元件。',10,565,1080,85,fill='#F2F2F2',size=21)
d.save()
print('4 editable draw.io documents prepared')

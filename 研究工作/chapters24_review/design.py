from pathlib import Path
from collections import defaultdict
from copy import deepcopy
from lxml import etree as E
import math,json,re

W=Path(__file__).resolve().parent
ROOT=W.parents[1]
drawing=W.parent/'chapters24'/'plates.py'
defs=drawing.read_text().split("\np=Plate('2-1'",1)[0]
exec(compile(defs,__file__,'exec'))
ORIG=W.parent/'v2_reference_uav'/'图01_工程线图.svg'
LOCAL=W.parent/'v2_engineering'/'图01_工程线图.svg'
CAD=W.parent/'final40'/'cad'
NS='http://www.w3.org/2000/svg'


def label(p,x,y,letter,title):
    p.rect(x,y-20,25,25,fill=INK,stroke='none',r=3)
    p.txt(x+12.5,y-2,letter,15,color='white',anchor='middle',bold=True)
    p.txt(x+36,y-1,title,20,bold=True)

def nested(p,source,index,view,rect):
    root=E.parse(str(source)).getroot()
    group=deepcopy(root.findall(f'{{{NS}}}g')[index])
    x,y,w,h=rect
    vx,vy,vw,vh=view
    scale=min(w/vw,h/vh)
    xx=x+(w-vw*scale)/2-vx*scale
    yy=y+(h-vh*scale)/2-vy*scale
    p.add(f'<g transform="translate({xx:.5f} {yy:.5f}) scale({scale:.6f})">'+E.tostring(group,encoding='unicode')+'</g>')

def spring(p,x,y,span,amplitude):
    p.line([(x,y)]+[(x+(-1)**i*amplitude,y+span*(i+1)/10) for i in range(9)]+[(x,y+span)],INK,1.7)

def platecad_note(p,y,source):
    p.line([(54,y),(1067,y)],RULE,1)
    p.txt(56,y+25,source,15,color=GRAY)

p=Plate('2-2','X500 V2 装机关系与 V4 末端局部工程视图')
label(p,61,89,'a','装机轴测')
label(p,747,89,'b','V4 末端轴测')
label(p,747,393,'c','足环与中心探头端视')
p.line([(726,108),(726,623)],RULE,1)
nested(p,ORIG,0,(0,0,657,498),(44,111,667,510))
nested(p,LOCAL,2,(225,0,116,109),(750,116,284,239))
nested(p,ORIG,1,(678,200,96.5,97),(742,414,286,199))
platecad_note(p,635,'轴测及端视取自 X500 V2 装机 STEP 与 V4 实体。c 图中三个周向足垫围绕中心线性探头。')
p.end()


p=Plate('2-3','曲面接触中的局部压缩、间隙与载荷分配')
label(p,57,84,'a','准静态曲面接触剖投影')
label(p,783,84,'b','逐足判定')
p.line([(756,112),(756,603)],RULE,1)
# A circular section, not a response curve or numerical test record.
cx,cy,R=382,856,481
def wall(x):
    return cy-math.sqrt(R*R-(x-cx)**2)
samples=[70+i*8 for i in range(82)]
p.add('<path d="M '+' L '.join(f'{x:.2f} {wall(x):.2f}' for x in samples)+
      f' L {samples[-1]} 564 L {samples[0]} 564 Z" fill="#E9EDF0" stroke="none"/>')
p.line([(x,wall(x)) for x in samples],INK,3)
p.line([(121,201),(679,222)],INK,3.4)
p.line([(121,193),(679,214)],INK,1.3)
p.line([(132,423),(693,423)],GRAY,1.1,'9 6')
p.txt(592,445,'名义壁面参考',14,color=GRAY)
p.flow([(102,272),(102,323)])
p.txt(74,257,'接近 z',16)
for x,name,loaded in [(171,'P1',True),(286,'P2',True),(606,'P3',False)]:
    y0=203+21*(x-121)/558
    wall_y=wall(x)
    end=wall_y if loaded else wall_y-32
    p.txt(x,y0-23,name,17,anchor='middle',bold=True)
    p.rect(x-15,y0+21,30,75,fill='#F1F6F9',stroke=BLUE)
    spring(p,x,y0+25,66,7)
    p.line([(x,y0),(x,y0+21)],INK,1.9)
    p.line([(x,y0+96),(x,end-8)],INK,2)
    p.rect(x-19,end-8,38,8,fill=BLUE if loaded else 'white',stroke=INK,sw=1.4)
    if loaded:
        p.flow([(x-43,end-4),(x-43,end-60)])
        p.txt(x-51,end-67,'fᵢ',16)
    else:
        p.line([(x+24,end),(x+46,end)],ORANGE,1.1)
        p.line([(x+24,wall_y),(x+46,wall_y)],ORANGE,1.1)
        p.line([(x+42,end),(x+42,wall_y)],ORANGE,1.2,'4 3')
        p.txt(x+48,end+22,'间隙',15,color=ORANGE)
x=421
z0=214
target=wall(x)
p.rect(x-19,z0+35,38,75,fill='#F0ECE6',stroke=INK,sw=1.7)
p.line([(x,z0),(x,z0+33)],INK,2.2)
p.line([(x,z0+110),(x,target-7)],INK,2.6)
p.rect(x-16,target-7,32,7,fill=INK,stroke=INK)
p.txt(x,z0-30,'中心探头',17,anchor='middle',bold=True)
p.flow([(x+45,target-4),(x+45,target-59)])
p.txt(x+50,target-70,'Q',16)
p.txt(100,539,'曲面壁板',17,bold=True)
p.txt(73,592,'各支足绘于同一展开投影，载荷与间隙用于解释状态。',15,color=GRAY)
p.card(782,125,268,94,'几何压缩量','δᵢ = z + rᵢᵀψ − gᵢ','随位姿与局部壁面高度变化')
p.flow([(916,219),(916,251)])
p.decision(780,251,275,111,'δᵢ > 0？')
p.flow([(916,362),(916,387)],'是',(936,382))
p.card(783,387,267,77,'压缩支足','fᵢ = kᵢ δᵢ',tone='blue')
p.flow([(1055,306),(1074,306),(1074,517),(1050,517)],warm=True)
p.txt(1070,486,'否',13,color=ORANGE,anchor='end')
p.card(783,485,267,74,'离壁支足','fᵢ = 0，保留间隙与足号',tone='warm')
p.strip(625,'汇总到末端','N = Σ fᵢ + Q。由受力足的位置和载荷确定偏载，再用 ΔX = CF 分析平移–倾转耦合。')
p.end()


p=Plate('2-5','近壁气动前馈、接触反馈与稳定裕度分级')
label(p,56,82,'a','多壁几何')
label(p,484,82,'b','前馈与接触反馈')
p.line([(454,106),(454,520)],RULE,1)
# Orthogonal ground/wall/ceiling drawing, with dimensions tied to the rotor plane.
for pts in [[(80,157),(412,157),(412,470),(80,470)],[(89,167),(402,167),(402,460),(89,460)]]:
    p.line(pts,INK,2.4)
for y in range(172,469,17):p.line([(413,y),(434,y-13)],RULE,1.1)
p.txt(82,142,'顶棚',16,bold=True);p.txt(82,499,'地面',16,bold=True)
p.txt(371,144,'侧壁',16,bold=True)
p.line([(127,292),(342,292)],INK,3)
p.line([(130,289),(198,284),(236,290),(267,286),(336,290)],INK,1.5)
p.rect(224,293,24,21,fill=PALE,stroke=INK)
p.line([(236,314),(236,344)],INK,2)
p.line([(142,344),(329,344)],INK,3)
p.txt(107,279,'桨盘平面',16)
for pts,txt,xy in [([(236,292),(236,172)],'h_c',(250,226)),
                   ([(180,292),(180,455)],'h_g',(194,416)),
                   ([(342,292),(399,292)],'h_w',(351,278))]:
    p.flow(pts)
    p.txt(*xy,txt,19,bold=True)
p.txt(81,519,'h/R 与姿态为模型输入，R 为桨半径。',15,color=GRAY)

p.card(487,122,256,98,'近壁气动模型','自由空间基准＋多壁修正','输出 ΔT、ΔQ 和 ΔM',tone='blue')
p.card(793,122,259,98,'姿态与接触力反馈','姿态、探头载荷与足端状态','合成闭环目标 / 残差观测')
p.flow([(412,234),(464,234),(464,170),(487,170)])
p.card(592,270,366,74,'合成目标总力与总力矩','w_d = w_att + w_contact + w_aero')
p.flow([(615,220),(615,244),(684,244),(684,270)])
p.flow([(922,220),(922,244),(868,244),(868,270)])
p.card(592,377,366,78,'更新分配矩阵并求解','限制推力、变化率与行程，保留姿态余量',tone='blue')
p.flow([(775,344),(775,377)])
p.card(592,485,366,61,'执行并估计稳定裕度','力、行程、摩擦、倾角与推力余量')
p.flow([(775,455),(775,485)])
p.flow([(958,515),(1070,515),(1070,170),(1052,170)],dash=True)
p.txt(1056,256,'反馈',14,anchor='end')
p.line([(55,566),(1066,566)],RULE,1)
for i,(title,lines) in enumerate([
 ('稳定接触',['裕度满足要求','稳持检测并持续监测']),
 ('稳定性预警',['裕度下降','降低载荷，恢复姿态']),
 ('卸载重对准',['偏载或接触状态可恢复','卸载、重对准、再加载']),
 ('紧急回撤',['触限、失稳或接触丢失','退出贴壁工况并留存记录'])
]):
    x=57+i*254
    p.card(x,590,238,83,title,*lines,tone='warm' if i else 'blue')
p.end()

def section_polys(p,source,projection):
    for name,polys in source.items():
        for wires in polys:
            vectors=[[projection(x,z) for x,z in poly] for poly in wires]
            paths=['M '+' L '.join(f'{x:.4f},{y:.4f}' for x,y in poly)+' Z' for poly in vectors]
            spring_part='coil' in name
            free_part=name.startswith(('51','57','58','59','10'))
            fill='#F1DDC5' if spring_part else '#FFFFFF' if free_part else 'url(#section_hatch)'
            p.add(f'<path d="{" ".join(paths)}" fill="{fill}" fill-rule="evenodd" stroke="{INK}" stroke-width="{1.6 if spring_part else 2}"/>')
            if p.cad:
                for v in vectors:
                    p.m.add_lwpolyline([p.point(x,y) for x,y in v],close=True,dxfattribs={'layer':'VISIBLE'})
                if not spring_part and not free_part:
                    hatch=p.m.add_hatch(dxfattribs={'layer':'SECTION'})
                    hatch.set_pattern_fill('ANSI31',scale=.8)
                    for j,v in enumerate(vectors):
                        hatch.paths.add_polyline_path([p.point(x,y) for x,y in v],is_closed=True,flags=1 if not j else 0)

def leader(p,end,corner,text,side):
    y=corner[1]
    x=corner[0]
    p.line([end,corner,(x+(10 if side=='right' else -10),y)],BLUE,1.25,layer='DIM')
    p.txt(x+(16 if side=='right' else -16),y+5,text,15,anchor='start' if side=='right' else 'end')

p=Plate('4-3','V4 法向导杆弹簧与中心探头芯的同源实体剖视',True)
p.add('<defs><pattern id="section_hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V8" stroke="#637781" stroke-width="1.1"/></pattern></defs>')
label(p,66,87,'a','通过一组弹簧导杆的轴向局部剖视')
label(p,601,87,'b','中心线性探头芯轴向剖视')
p.line([(560,113),(560,584)],RULE,1)
normal=json.loads((W/'normal_section.json').read_text())
probe=json.loads((CAD.parent/'section.json').read_text())
left=lambda x,z:(276+9.9*x,183+(94-z)*9.9)
right=lambda x,z:(810+6.9*x,202+(34-z)*6.9)
section_polys(p,normal,left)
section_polys(p,probe,right)
p.line([left(0,97),left(0,54)],BLUE,1.1,'15 5 3 5',layer='CENTER')
p.line([right(0,39),right(0,6)],BLUE,1.1,'15 5 3 5',layer='CENTER')
leader(p,left(-2.7,76.1),(139,328),'法向弹簧','left')
leader(p,left(0,84),(405,272),'导杆轴线','right')
leader(p,left(4.1,63.5),(398,491),'下弹簧座','right')
leader(p,right(7.4,25),(914,253),'固定壳体','right')
leader(p,right(-2.7,22),(718,267),'同轴压簧','left')
leader(p,right(4.5,10.2),(930,417),'中心探头','right')
p.txt(276,561,'名义弹簧工作安装长 24 mm',17,anchor='middle',bold=True)
p.txt(810,472,'探头突出量 2.522 mm',17,anchor='middle',bold=True)
p.txt(810,496,'探头名义回缩行程 5.000 mm',16,anchor='middle')
p.rect(57,602,1009,73,fill='#F5F8FA',stroke=RULE)
p.txt(74,627,'图纸基准',17,bold=True)
p.txt(74,651,'剖面取自项目 V4 STEP，两处弹簧沿各自导杆轴线剖开。独立伸缩支足属于待研究构型。',15)
p.end()


p=Plate('4-4','接触测量的坐标汇聚、状态判定与约束分配')
label(p,57,84,'a','四个测量点到基座坐标系')
label(p,608,84,'b','状态驱动的动力分配')
p.line([(579,115),(579,578)],RULE,1)
cx,cy=298,314
p.circle(cx,cy,140,'#F6F9FB',INK,2.6)
p.circle(cx,cy,101,'none',GRAY,1.2,'10 6')
p.circle(cx,cy,31,PALE,INK,2)
coords=[]
for i,t in enumerate((-90,30,150),1):
    x,y=cx+101*math.cos(math.radians(t)),cy+101*math.sin(math.radians(t))
    coords.append((x,y))
    p.circle(x,y,20,'#EAF4FA',BLUE,1.75)
    p.line([(cx,cy),(x,y)],BLUE,1.1,'5 5')
    p.flow([(x,y),(x+(x-cx)/3,y+(y-cy)/3)])
    p.txt(x+22,y-9,f'P{i}',15,bold=True)
p.txt(cx,cy+5,'Q',16,anchor='middle',bold=True)
p.flow([(cx,cy),(cx+66,cy)])
p.flow([(cx,cy),(cx,cy-70)])
p.txt(cx+71,cy+6,'x_E',16);p.txt(cx-26,cy-75,'y_E',16)
p.txt(66,145,'局部坐标已校正零点、重力与时标。',16,color=GRAY)
p.txt(66,495,'旋转到 E 后，由 Jᵢᵀ 汇聚力及力矩（式 4.5–4.6）。',16)
p.txt(66,525,'rᵢ 用于偏载判定，Sμ = Fₜ/(μFₙ) 用于滑移判定。',16)
p.txt(66,552,'保留各足读数及接触状态，便于复核离壁。',16,color=GRAY)
p.card(610,122,418,88,'特征与状态','力、力矩、倾角、行程、壁距与持续时间','判定软接触、对准、稳持或异常')
p.flow([(438,313),(564,313),(564,165),(610,165)])
p.card(610,248,418,87,'构造期望合力与力矩','w_d = w_att + w_contact + w_aero','随末端形态更新 A(qₘ)，按稳定裕度调权')
p.flow([(817,210),(817,248)])
p.card(610,373,418,86,'约束求解','0 ≤ uᵢ ≤ uᵢ,max，且限制推力变化率','保留推力饱和、接触丢失与控制残差',tone='blue')
p.flow([(817,335),(817,373)])
p.card(610,495,418,70,'仿真与半实物验证','记录旋翼指令、姿态与各足载荷')
p.flow([(817,459),(817,495)])
p.flow([(1028,530),(1060,530),(1060,158),(1028,158)],dash=True)
p.txt(1051,387,'反馈',14,anchor='end')
p.strip(611,'复核关注点','使用同一方向和时间基准复算合力与力矩。足端卸载或接触丢失时保留失败工况。')
p.end()


p=Plate('4-7','V4 末端台架布置、测力截面与同步采集')
label(p,57,84,'a','现有 V4 末端与拟建试验夹具')
# Exact lateral B-rep line projection, rotated so increasing approach goes right.
local=E.parse(str(CAD/'front.svg')).getroot()
elements=[node for node in local.iter() if isinstance(node.tag,str) and node.tag.split('}')[-1]=='path']
shapes=[]
for node in elements:
    raw=iter(map(float,re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?",node.get('d'))))
    points=list(zip(raw,raw))
    if len(points)>1:shapes.append(points)
points=[v for sh in shapes for v in sh]
lo=min(x for x,y in points);hi=max(x for x,y in points)
gain=3.10
transform=lambda x,y:(512+(x-lo)*gain,267-y*gain)
for sh in shapes:
    p.line([transform(x,y) for x,y in sh],INK,1.35)
mright=transform(hi,0)[0]
wall_x=mright+15
p.line([(72,267),(997,267)],BLUE,1.0,'16 5 3 5')
# Feed table, in-series total sensor and wall are schematic; V4 outline is preserved.
p.rect(80,365,395,29,fill=PALE,stroke=INK,sw=2.0)
p.rect(114,304,308,47,fill='white',stroke=INK,sw=2)
p.line([(114,350),(422,350)],INK,2.3)
p.rect(248,209,169,95,fill='white',stroke=INK,sw=2.1)
p.rect(417,239,43,56,fill='#E4EFF6',stroke=INK,sw=2)
p.rect(460,250,52,34,fill='white',stroke=INK,sw=2)
p.rect(wall_x,118,23,256,fill='#E7EAEC',stroke=INK,sw=2.4)
p.line([(wall_x+23,351),(wall_x+112,393),(wall_x+23,393)],INK,2.1)
p.line([(78,405),(1023,405)],INK,2.5)
p.flow([(269,166),(377,166)])
p.txt(271,151,'进给 xₙ',17,bold=True)
leader(p,(144,351),(123,319),'线性进给台','left')
leader(p,(438,242),(416,195),'总反力 N 测点','left')
leader(p,(mright-12,267),(892,215),'探头力 Q 测点','right')
leader(p,(wall_x+10,132),(930,122),'可调壁板','right')
p.txt(70,436,'末端轮廓采用同版 V4 CAD。壁板角度、夹具孔位与器件规格以预试和选型为准。',15,color=GRAY)
label(p,57,486,'b','两路力及位移信号共用触发和时标')
for i,(title,body) in enumerate([
    ('总力通道 N','进给台与末端之间串联'),
    ('探头力通道 Q','中心探头独立测量'),
    ('位移与倾角','校核接触状态与触限'),
    ('足端及接触观测','按器件条件配置'),
]):
    x=58+i*252
    p.card(x,511,235,72,title,body,tone='blue' if i<2 else 'plain')
    p.flow([(x+117,583),(x+117,610)])
p.rect(58,610,991,61,fill='#EEF4F8',stroke=BLUE)
p.txt(553,645,'同一触发 → 校准和时间对齐 → 原始波形、工况编号与异常时刻归档',19,bold=True,anchor='middle')
p.end()

(ART/'索引.json').write_text(json.dumps(figures,ensure_ascii=False,indent=2))

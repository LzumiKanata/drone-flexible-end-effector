from pathlib import Path
import math,json
from lxml import etree as E
W=Path(__file__).resolve().parent
prior=(W.parent/'chapters24_review'/'design.py').read_text().split("\np=Plate('2-2'",1)[0]
prior=prior.replace("drawing=W.parent/'chapters24'/'plates.py'","drawing=W.parent/'chapters24'/'plates.py'")
exec(compile(prior,__file__,'exec'))
def projected(p,name,frame,width=1.6):
    lines=json.loads((W/f'{name}.json').read_text())
    pts=[v for line in lines for v in line]
    lo=[min(v[d] for v in pts) for d in (0,1)]
    hi=[max(v[d] for v in pts) for d in (0,1)]
    x,y,w,h=frame
    k=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))
    cx=(hi[0]+lo[0])/2;cy=(hi[1]+lo[1])/2
    for line in lines:
        p.line([(x+w/2+k*(a-cx),y+h/2+k*(b-cy)) for a,b in line],INK,width)
    return k


def key(p,x,y,text,color=BLUE):
    p.circle(x,y-5,4.6,color,color,1.3)
    p.txt(x+14,y,text,15.5)

def mathtext(p,x,y,t,size=22,anchor='start'):
    p.txt(x,y,t,size,anchor=anchor)

p=Plate('2-2','X500 V2 装机轴测与 V4 三足末端的接触侧视图')
label(p,57,86,'a','沿检测侧观察整机')
label(p,640,86,'b','V4 接触端斜视')
label(p,640,407,'c','沿探头轴线观察接触端')
p.line([(612,107),(612,614)],RULE,1)
if (W/'assembly_front.json').exists():
    projected(p,'assembly_front',(54,113,538,493),.97)
else:
    nested(p,ORIG,0,(0,0,657,498),(54,113,538,493))
projected(p,'v4_front',(641,109,398,261),1.73)
nested(p,ORIG,1,(678,200,96.5,97),(727,425,270,158))
platecad_note(p,631,'取自同一套 X500 V2 装机 CAD 与 V4 分件。c 图可直接辨认三个周向足垫与独立中心探头。')
p.end()


p=Plate('2-3','变曲率壁面的接触压缩、离壁与弹簧构造')
label(p,59,84,'a','四接触结构的等效机理')
label(p,756,84,'b','V4 法向弹簧局部放大')
# A geometrically defined curved wall, with explicitly different local contact heights.
center=366
base=855
radius=467
def wall(x):
    return base-math.sqrt(radius*radius-(x-center)**2)
wall_line=[(x,wall(x)) for x in range(69,718,6)]
p.add('<path d="M '+' L '.join(f'{x:.2f} {y:.2f}' for x,y in wall_line)+' L 717,564 L 69,564 Z" fill="#ECF1F3"/>')
p.line(wall_line,INK,3.1)
p.line([(94,193),(690,218)],INK,5)
p.line([(94,202),(690,227)],INK,1.7)
p.line([(89,449),(711,449)],GRAY,1.0,'11 6')
p.txt(379,474,'名义壁面参考',14,color=GRAY)
p.txt(90,533,'变曲率壁面',18,bold=True)
p.line([(730,108),(730,565)],RULE,1)
for x,i,contact in [(151,1,True),(281,2,True),(614,3,False)]:
    upper=201+(x-94)*25/596
    end=wall(x)-(0 if contact else 35)
    p.txt(x,upper-23,f'P{i}',18,anchor='middle',bold=True)
    p.rect(x-19,upper+24,38,101,fill='#F2F6F8',stroke=BLUE,sw=1.8)
    p.line([(x,upper),(x,upper+26)],INK,2)
    p.line([(x-12,upper+78),(x+12,upper+78)],INK,2)
    p.line([(x,upper+78),(x,end-7)],INK,2)
    spring(p,x,upper+29,44,8)
    p.rect(x-16,end-7,32,7,fill=BLUE if contact else 'white',stroke=INK,sw=1.3)
    # Parallel piston symbol is separated from the spring.
    xx=x+36
    p.line([(x+19,upper+38),(xx,upper+38),(xx,upper+54)],GRAY,1.25)
    p.rect(xx-6,upper+54,12,24,fill='white',stroke=GRAY,sw=1.2)
    p.line([(xx,upper+64),(xx,upper+111),(x+1,upper+111)],GRAY,1.25)
    if contact:
        p.flow([(x-39,end-4),(x-39,end-55)])
        mathtext(p,x-49,end-66,'fᵢ',17)
    else:
        p.line([(x+21,end),(x+27,end),(x+27,wall(x)),(x+21,wall(x))],ORANGE,1.45)
        p.txt(x+34,end+24,'离壁间隙',15,color=ORANGE)
center_x=422
beg=222
y=wall(center_x)
p.txt(center_x,beg-28,'中心探头',17,anchor='middle',bold=True)
p.rect(center_x-23,beg+25,46,91,fill='#F2EDE6',stroke=INK,sw=2.0)
p.line([(center_x,beg),(center_x,beg+25)],INK,2.25)
p.line([(center_x,beg+116),(center_x,y-7)],INK,2.25)
p.rect(center_x-16,y-7,32,7,fill=INK,stroke=INK)
p.flow([(center_x+49,y-2),(center_x+49,y-57)])
mathtext(p,center_x+55,y-60,'Q',18)
projected(p,'spring',(785,122,236,270),1.6)
p.line([(900,130),(900,397)],GRAY,1.0,'12 6 2 6')
p.txt(900,419,'从 V4 CAD 投影，保留实际簧圈',15,anchor='middle')
p.txt(900,449,'仅示现有法向缓冲元件',15,anchor='middle',color=GRAY)
p.line([(749,470),(1062,470)],RULE,1)
key(p,764,506,'压缩支足  δᵢ > 0，fᵢ = kᵢ δᵢ')
key(p,764,543,'离壁支足  δᵢ ≤ 0，fᵢ = 0',ORANGE)
p.line([(57,589),(1062,589)],RULE,1.35)
p.txt(63,620,'几何压缩量',17,bold=True)
mathtext(p,63,650,'δᵢ = z + rᵢᵀψ − gᵢ',22)
p.txt(395,620,'总反力与探头分流',17,bold=True)
mathtext(p,395,650,'N = Σ fᵢ + Q',22)
p.txt(743,620,'位移与空间柔度',17,bold=True)
mathtext(p,743,650,'ΔX = CF',22)
p.end()


p=Plate('2-5','近壁几何定义、气动模型与稳定接触闭环')
label(p,59,83,'a','以第 i 个桨盘中心为距离基准')
label(p,467,83,'b','气动前馈与接触反馈')
p.line([(443,106),(443,539)],RULE,1)
bcolor='#C5D4DB'
p.rect(57,132,361,20,fill='#EDF2F5',stroke='none')
p.rect(399,151,19,344,fill='#EDF2F5',stroke='none')
p.rect(57,495,361,20,fill='#EDF2F5',stroke='none')
p.line([(59,152),(399,152),(399,495),(59,495)],INK,2.7)
for y in range(170,491,16):
    p.line([(400,y),(416,y-12)],bcolor,1)
p.txt(70,141,'顶棚',15,bold=True)
p.txt(344,136,'侧壁',15,bold=True)
p.txt(70,535,'地面',15,bold=True)
ox,oy=212,326
p.line([(111,oy),(311,oy)],INK,2.9)
p.rect(ox-14,oy+2,28,29,fill=PALE,stroke=INK,sw=1.8)
p.circle(ox,oy,4.7,INK,INK)
p.line([(ox,oy-15),(ox,oy+82)],GRAY,1.1,'7 4')
p.txt(106,311,'桨盘平面',15)
p.txt(105,408,'桨盘中心',16)
p.line([(172,401),(187,372),(ox,oy+7)],BLUE,1.1)
for pts,xy,t in [([(ox,oy-6),(ox,155)],(229,232),'h_c'),
                 ([(ox+6,oy),(396,oy)],(343,310),'h_w'),
                 ([(ox,oy+37),(ox,493)],(229,448),'h_g')]:
    p.flow(pts)
    p.txt(*xy,t,19,bold=True)
p.txt(71,180,'局部剖面示意',15,color=GRAY)
p.card(468,127,269,102,'近壁气动模型','输入 h_g、h_w、h_c、θ','修正各桨 Tᵢ、Qᵢ 与 Mᵢ',tone='blue')
p.card(775,127,286,102,'接触与姿态状态','输入姿态、各足力、行程','估计接触状态与姿态误差')
p.flow([(418,203),(459,203),(459,175),(468,175)])
p.card(527,268,463,80,'合成控制目标与更新分配矩阵','w_d = w_att + w_contact + w_aero','A 随壁距、姿态与末端形态 qₘ 更新')
p.flow([(604,229),(604,250),(665,250),(665,268)])
p.flow([(919,229),(919,250),(854,250),(854,268)])
p.card(527,379,463,73,'约束优化与执行','限制推力与变化率，核查力峰、倾角、行程',tone='blue')
p.flow([(758,348),(758,379)])
p.card(527,482,463,68,'测量与残差更新','以新位姿和接触量更新状态，补偿未建模残差')
p.flow([(758,452),(758,482)])
p.flow([(990,517),(1074,517),(1074,176),(1061,176)],dash=True)
p.txt(1056,369,'反馈',15,anchor='end')
p.line([(56,577),(1067,577)],RULE,1)
for i,(head,description,act) in enumerate([
 ('稳持','稳定裕度满足要求','继续检测'),('预警','裕度接近下限','减载并恢复姿态'),
 ('卸载重对准','可恢复的偏载或接触异常','卸载后重对准'),('紧急回撤','触限、失稳或接触丢失','退出贴壁并保留记录'),
]):
    p.card(57+253*i,600,241,79,head,description,act,tone='blue' if not i else 'warm')
p.end()

def raw_side(p,source,x,y,gain):
    local=E.parse(str(source)).getroot()
    shapes=[]
    for node in local.iter():
        if not isinstance(node.tag,str) or node.tag.split('}')[-1]!='path':
            continue
        raw=iter(map(float,re.findall(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?",node.get('d'))))
        pts=list(zip(raw,raw))
        if len(pts)>1:shapes.append(pts)
    lo=min(a for pts in shapes for a,b in pts)
    hi=max(a for pts in shapes for a,b in pts)
    for pts in shapes:
        p.line([(x+(a-lo)*gain,y-b*gain) for a,b in pts],INK,1.38)
    return x+(hi-lo)*gain

def cut_shapes(p,source,xy):
    for name,polys in source.items():
        for wires in polys:
            v=[[xy(x,y) for x,y in wire] for wire in wires]
            paths=['M '+' L '.join(f'{x:.2f} {y:.2f}' for x,y in verts)+' Z' for verts in v]
            spring_piece='coil' in name
            fill='#F2DDC6' if spring_piece else '#FFFFFF' if name.startswith(('51','57','58','59','10')) else 'url(#hatch)'
            p.add(f'<path d="{" ".join(paths)}" fill="{fill}" fill-rule="evenodd" stroke="{INK}" stroke-width="1.48"/>')
            if p.cad:
                for pts in v:
                    p.m.add_lwpolyline([p.point(x,y) for x,y in pts],close=True,dxfattribs={'layer':'VISIBLE'})
                if fill.startswith('url'):
                    hatch=p.m.add_hatch(dxfattribs={'layer':'SECTION'})
                    hatch.set_pattern_fill('ANSI31',scale=.8)
                    for i,pts in enumerate(v):
                        hatch.paths.add_polyline_path([p.point(x,y) for x,y in pts],is_closed=True,flags=1 if not i else 0)

p=Plate('4-3','V4 导向压簧的装配分解、轴向剖视与探头芯对照',True)
p.add('<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V7" stroke="#5E747F" stroke-width=".75"/></pattern></defs>')
for x,letter,heading in [(56,'a','导杆与压簧的装配顺序'),(403,'b','法向单元工作剖面'),(735,'c','独立中心探头芯')]:
    label(p,x,84,letter,heading)
for x in (375,709):
    p.line([(x,108),(x,566)],RULE,1)
projected(p,'normal_explode',(98,108,230,388),1.5)
p.line([(213,115),(213,504)],GRAY,1.1,'14 5 2 5',layer='CENTER')
for y,t in [(144,'导杆'),(221,'上弹簧座'),(328,'压簧'),(466,'下弹簧座')]:
    p.line([(236,y-5),(258,y-5)],BLUE,1.2,layer='DIM')
    p.txt(264,y,t,14.5)
normal=json.loads((W.parent/'chapters24_review'/'normal_section.json').read_text())
pmap=lambda x,z:(540+8.4*x,147+(94-z)*8.4)
cut_shapes(p,normal,pmap)
p.line([(540,113),(540,475)],GRAY,1.15,'13 5 2 5',layer='CENTER')
p.txt(540,508,'名义安装长 24 mm',16,anchor='middle',bold=True)
p.txt(540,535,'线材截面取自 STEP',14.5,anchor='middle')
probe=json.loads((CAD.parent/'section.json').read_text())
cut_shapes(p,probe,lambda x,z:(895+5.7*x,193+(40-z)*5.7))
p.line([(895,154),(895,415)],GRAY,1.15,'13 5 2 5',layer='CENTER')
p.txt(895,452,'探头突出量 2.522 mm',16,anchor='middle',bold=True)
p.txt(895,480,'名义回缩行程 5.000 mm',16,anchor='middle')
p.line([(54,580),(1064,580)],RULE,1)
p.txt(60,615,'现有结构',16,bold=True)
p.txt(185,615,'法向弹簧与探头压簧沿各自导向轴工作。左图仅拉开装配位置，零件形状来自 V4。',16)
p.txt(60,654,'后续研究',16,bold=True)
p.txt(185,654,'独立伸缩支足可在轴向座处开展预紧调节方案对照，比较刚度、回差和保持能力。',16)
p.end()


p=Plate('4-4','多点测量坐标关系与受约束旋翼动力分配')
label(p,57,86,'a','传感器局部坐标转换')
label(p,593,86,'b','接触判定和动力分配')
p.line([(562,112),(562,566)],RULE,1)
# Place the coordinate frame outside the contact layout so it cannot cover the probe or channel labels.
cx,cy=262,313
p.circle(cx,cy,122,'#F7FAFC',INK,2.55)
p.circle(cx,cy,90,'none',GRAY,1.15,'10 6')
p.circle(cx,cy,22,'#E8F1F7',INK,1.7)
p.txt(cx,cy+5,'Q',16,anchor='middle',bold=True)
offsets=[(262,223,262,181,'P1'),(340,358,407,403,'P2'),(184,358,113,403,'P3')]
for x,y,tx,ty,t in offsets:
    p.circle(x,y,14,PALE,BLUE,1.5)
    p.line([(x,y),(tx,ty+7)],BLUE,1.1)
    p.txt(tx,ty,t,16,anchor='middle',bold=True)
for (x,y),(a,b),name in [((437,263),(486,263),'x_E'),((437,263),(437,214),'y_E')]:
    p.flow([(x,y),(a,b)])
    p.txt(a+8,b+4,name,15)
p.circle(437,263,3.6,INK)
p.txt(451,295,'基座 E',15,anchor='middle')
p.txt(58,129,'按安装位姿把各传感器的局部测量变换到 E。',16,color=GRAY)
p.card(58,480,470,76,'校准与汇聚','统一时标与符号，校零点、重力和惯性项','经雅可比转置汇聚中心与各足的力和力矩')
p.card(600,129,433,83,'特征解算','三足载荷占比 rᵢ 与切向滑移指标 Sμ','结合倾角、行程和壁距形成接触特征')
p.flow([(528,516),(575,516),(575,172),(600,172)])
p.card(600,244,433,82,'识别接触状态','阈值、持续时间和滞回共同判定','区分初触、对准、稳持和异常')
p.flow([(816,212),(816,244)])
p.card(600,359,433,83,'合成目标并求解','姿态、接触和气动修正合成 w_d','A(qₘ) 随形态更新，限制推力及变化率',tone='blue')
p.flow([(816,326),(816,359)])
p.card(600,476,433,78,'执行并校验','仿真或半实物记录指令、姿态及足端信号','核对饱和、离壁与配对工况')
p.flow([(816,442),(816,476)])
p.flow([(1033,517),(1067,517),(1067,170),(1033,170)],dash=True)
p.txt(1055,348,'反馈',14,anchor='end')
p.line([(55,585),(1055,585)],RULE,1)
p.txt(62,617,'式（4.5）–（4.8）对应校准、坐标汇聚与状态判定。式（4.9）–（4.11）对应目标合成与分配。',15.5)
p.txt(62,653,'单足离壁、测量失效和推力饱和按工况编号单独记录。',15.5,color=GRAY)
p.end()


p=Plate('4-7','V4 台架总布置与双导轨进给端装配')
label(p,57,83,'a','同轴进给与两路独立测力')
# The feed concept is rendered from its own STEP; V4 geometry keeps the project coordinate scale.
projected(p,'feed_side',(72,149,385,198),1.29)
p.line([(69,242),(1025,242)],BLUE,1.05,'13 5 2 5')
p.rect(435,224,37,35,fill=PALE,stroke=INK)
p.rect(472,230,43,23,fill='white',stroke=INK)
xwall=raw_side(p,CAD/'front.svg',515,242,2.83)+12
p.rect(xwall,109,24,264,fill='#EAEDF0',stroke=INK,sw=2.4)
p.line([(xwall+24,332),(xwall+111,385),(xwall+24,385)],INK,2)
p.line([(56,385),(1059,385)],INK,2.35)
p.flow([(281,135),(385,135)])
p.txt(286,120,'法向进给 xₙ',16,bold=True)
p.line([(449,222),(429,190),(349,190)],BLUE,1.35)
p.txt(347,179,'总反力 N',16,anchor='end')
p.line([(xwall-28,243),(xwall+30,200),(xwall+86,200)],BLUE,1.35)
p.txt(xwall+89,205,'探头力 Q',16)
p.txt(917,119,'可调壁板',16,bold=True)
p.txt(67,414,'夹具与进给台为拟建构型。右侧末端轮廓直接取自 V4 侧投影。',15,color=GRAY)
label(p,57,462,'b','进给端局部轴测')
label(p,612,462,'c','采集与同步')
p.line([(586,474),(586,668)],RULE,1)
projected(p,'feed_iso',(65,472,385,195),1.39)
p.txt(459,510,'台板、双导轨',14.5)
p.txt(459,541,'驱动与传动件',14.5)
p.txt(459,573,'滑台与测力安装面',14.5)
p.txt(459,606,'具体器件待选型',14.5,color=GRAY)
p.card(614,491,425,70,'同步测量','总力 N、探头力 Q、位移和倾角',tone='blue')
p.flow([(826,561),(826,592)])
p.card(614,592,425,73,'记录与复核','统一触发、空载调零，保存原波形及工况编号')
p.end()

(ART/'索引.json').write_text(json.dumps(figures,ensure_ascii=False,indent=2))

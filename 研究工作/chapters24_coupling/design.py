from pathlib import Path
from copy import deepcopy
from lxml import etree as E
W=Path(__file__).resolve().parent
ref=W.parent/'chapter2_view'
exec(compile((ref/'design.py').read_text().split("\np=Plate('2-2'",1)[0],__file__,'exec'))
def source_view(p,name,box,weight=1.25):
    return projected(p,name,box,weight)

def inward(p,a,b,color=BLUE):
    m=((a[0]+b[0])/2,(a[1]+b[1])/2)
    p.line([m,a],color,1.1,arrow=True)
    p.line([m,b],color,1.1,arrow=True)
def call(p,pts,t,pos,color=INK):
    p.line(pts,BLUE,1.10)
    p.txt(*pos,t,15,color=color)
def band(p,y,heading,t):
    p.line([(55,y),(1067,y)],RULE,1.15)
    p.txt(62,y+27,heading,17,bold=True)
    p.txt(208,y+27,t,15.3)
def centroid(values):
    return sum(values)/len(values)

p=Plate('2-2','X500 V2 装机的新轴测角度与 V4 接触端视图')
label(p,58,83,'a','从检测端斜上方观察整机')
label(p,741,83,'b','末端局部')
label(p,741,397,'c','接触端正视')
source_view(p,'airfront',(60,106,641,512),1.17)
source_view(p,'v4_front',(743,116,290,235),1.7)
nested(p,ORIG,1,(678,200,96.5,97),(753,423,267,180))
p.line([(715,111),(715,620)],RULE,1.1)
band(p,637,'同源 CAD','按 X500 V2 的另一侧重新投影。b、c 使用同版 V4 零件，桨叶保留规格示意。')
p.end()


p=Plate('2-3','曲面贴合中支足压缩、中心探头受力与局部离壁')
label(p,58,84,'a','沿局部接触法线展开的四支路')
label(p,781,84,'b','同一时刻的接触状态')
curve_cx=367
curve_cy=1007
radius=571
left=77;right=745
wall=lambda x:curve_cy-math.sqrt(radius*radius-(x-curve_cx)**2)
xs=[left+(right-left)*k/104 for k in range(105)]
p.add('<path d="M '+' L '.join(f'{x:.3f},{wall(x):.3f}' for x in xs)+
    f' L {right} 558 L {left} 558 Z" fill="#E7ECEF"/>')
p.line([(x,wall(x)) for x in xs],INK,2.9)
p.txt(89,529,'曲面壁板',17,bold=True)
# The deployed height is drawn along each local support axis. The soft pad follows the local wall tangent.
fixtures=[(168,'P1',1),(309,'P2',1),(452,'Q',2),(628,'P3',0)]
for x,code,state in fixtures:
    top=194+0.034*(x-168)
    p.txt(x,top-28,'中心探头 Q' if state==2 else code,18,anchor='middle',bold=True)
    yy=wall(x)
    gap=34 if state==0 else 0
    end=yy-gap
    tilt=math.degrees(math.atan2(x-curve_cx,math.sqrt(radius**2-(x-curve_cx)**2)))
    down=top+139
    p.line([(x,top-12),(x,end+16)],GRAY,.9,'10 4 2 4')
    if state!=2:
        # Actual helix line shape inside each explanatory module, with two seats and a guide axis.
        px=x-28
        p.rect(px,top+20,56,102,fill='white',stroke=INK,sw=1.8)
        p.rect(px+2,top+29,52,8,fill=PALE,stroke=INK,sw=1.1)
        p.rect(px+2,top+105,52,8,fill=PALE,stroke=INK,sw=1.1)
        source_view(p,'spring',(x-22,top+37,43,67),1.15)
        p.line([(x,top+113),(x,end-9)],INK,2.6)
        # Parallel damper has its own body and telescoping rod.
        dx=x+46
        p.rect(dx-7,top+50,14,47,fill='#F2F6F8',stroke=BLUE,sw=1.35)
        p.line([(x+28,top+33),(dx,top+33),(dx,top+50)],BLUE,1.45)
        p.line([(dx,top+69),(dx,down),(x+1,down)],BLUE,1.45)
    else:
        p.rect(x-23,top+27,46,95,fill='#F0ECE6',stroke=INK,sw=1.8)
        p.rect(x-12,top+107,24,45,fill='white',stroke=INK,sw=1.6)
        p.line([(x,top+152),(x,end-8)],INK,2.5)
        p.circle(x,top+57,5.2,INK,INK)
    p.line([(x,top),(x,top+20)],INK,1.9)
    color=ORANGE if not state else INK if state==2 else BLUE
    p.add(f'<g transform="rotate({tilt:.2f},{x},{end})">')
    p.rect(x-17,end-9,34,9,fill='white' if not state else color,stroke=color,sw=1.5,r=2)
    p.add('</g>')
    if state:
        nx=(x-curve_cx)/radius
        nz=-(curve_cy-yy)/radius
        p.flow([(x-35,end-1),(x-35+44*nx,end+43*nz)])
        p.txt(x-43+44*nx,end+43*nz-8,'Q' if state==2 else f'f{1 if x==168 else 2}',17)
    else:
        inward(p,(x+31,end),(x+31,yy),ORANGE)
        p.txt(x+42,end+22,'间隙',16,color=ORANGE)
p.line([(117,192),(684,211)],INK,4.4)
p.flow([(93,243),(93,291)])
p.txt(82,230,'z',17,bold=True)
p.txt(93,586,'三支足为正文提出的独立顺应构型。簧圈用于表达元件几何，未给定支足制造尺寸。',15,color=GRAY)
p.line([(762,106),(762,569)],RULE,1)
p.card(785,129,265,86,'P1、P2 接触','δᵢ > 0，fᵢ = kᵢ δᵢ','法向载荷传回足环',tone='blue')
p.card(785,239,265,86,'中心探头接触','Q 为检测支路反力','与足端载荷分别统计')
p.card(785,349,265,86,'P3 离壁','δ₃ ≤ 0，f₃ = 0','保留足号及局部间隙',tone='warm')
p.txt(788,477,'δᵢ = z + rᵢᵀψ − gᵢ',21,bold=True)
p.txt(788,517,'N = Σ fᵢ + Q',21,bold=True)
band(p,627,'读图要点','接触垫随所在局部切线绘制，力箭头沿局部法线。离壁支足没有反力，中心探头单独分流。')
p.end()


p=Plate('2-5','三向壁距定义、状态相关气动修正与贴壁控制回路')
label(p,58,82,'a','壁距测量基准')
label(p,463,82,'b','前馈与闭环的完整信号路径')
p.line([(435,104),(435,521)],RULE,1)
ceil,ground,xc,yc=133,305,234,220
p.txt(72,122,'竖直剖面',16,bold=True)
p.line([(80,ceil),(406,ceil)],INK,2.5)
p.line([(80,ground),(406,ground)],INK,2.5)
for x in range(81,401,14):
    p.line([(x,ceil),(x+8,ceil-8)],RULE,1)
    p.line([(x,ground),(x+8,ground+8)],RULE,1)
p.line([(155,yc),(295,yc)],INK,3)
p.circle(xc,yc,4,INK)
inward(p,(xc,yc-5),(xc,ceil+2))
inward(p,(xc,yc+5),(xc,ground-2))
p.txt(248,175,'h_c',17,bold=True)
p.txt(248,270,'h_g',17,bold=True)
p.txt(316,151,'顶棚',15)
p.txt(316,291,'地面',15)
p.txt(169,206,'桨盘中心 Oᵢ',14.5)
p.txt(72,352,'俯视投影',16,bold=True)
p.line([(376,362),(376,495)],INK,2.5)
for y in range(366,493,16):
    p.line([(376,y),(388,y-8)],RULE,1)
p.circle(219,425,47,'#F3F8FA',BLUE,1.9)
p.circle(219,425,4,INK)
p.line([(219,425),(173,425)],BLUE,1.1)
p.txt(177,410,'R',16,bold=True)
inward(p,(223,425),(374,425))
p.txt(306,412,'h_w',17,bold=True)
p.txt(385,484,'侧壁',15)
p.txt(72,516,'三向距离均以 Oᵢ 为基准。',15,color=GRAY)
p.card(468,125,265,90,'在线壁距与姿态','h_g、h_w、h_c、θ','更新近壁修正与 A 的输入',tone='blue')
p.card(780,125,277,90,'姿态与接触反馈','位姿、探头力、三足力与行程','形成 w_att 与 w_contact')
p.card(468,249,265,91,'旋翼近壁模型','Tᵢ、Qᵢ、Mᵢ 的修正','台架／CFD／代理模型辨识')
p.flow([(600,215),(600,249)])
p.card(780,249,277,91,'分配与约束','w_d = w_att + w_contact + w_aero','推力、变化率、倾角、力峰、行程',tone='blue')
p.flow([(733,295),(780,295)])
p.flow([(918,215),(918,249)])
p.card(780,371,277,68,'旋翼与柔顺末端','执行并产生新位姿和接触状态')
p.flow([(918,340),(918,371)])
p.card(468,371,265,68,'残差观测与裕度','更新未建模扰动和安全边界')
p.flow([(780,405),(733,405)])
p.flow([(600,371),(600,340)],warm=True,dash=True)
p.flow([(1057,406),(1075,406),(1075,168),(1057,168)],dash=True)
p.txt(1066,358,'反馈',14,anchor='end',color=GRAY)
p.rect(469,467,587,54,fill='#F1F6F8',stroke=RULE)
p.txt(485,490,'稳定裕度由接触力、行程、摩擦、倾角与推力余量共同评估。',15.5)
p.txt(485,512,'各项阈值按平台选型、台架辨识和预试设定。',15,color=GRAY)
p.flow([(600,439),(600,466)],warm=True)
p.line([(55,550),(1067,550)],RULE,1.15)
for i,(head,desc,action) in enumerate([
    ('稳持','裕度满足要求','继续检测与监测'),
    ('预警','裕度下降','减载并恢复姿态'),
    ('卸载重对准','接触异常且可恢复','卸载后重新对准'),
    ('紧急回撤','触限、失稳或接触丢失','退出贴壁并留存记录')
]):
    p.card(57+i*253,575,241,92,head,desc,action,tone='blue' if i==0 else 'warm')
p.end()

a=(ref/'design.py').read_text()
exec(compile(a[a.index('\ndef cut_shapes'):a.index("\np=Plate('4-3'")],__file__,'exec'))
p=Plate('4-3','V4 压簧装配基准、法向导向及探头芯回缩',True)
p.add('<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V7" stroke="#6A7D86" stroke-width=".75"/></pattern></defs>')
label(p,57,83,'a','法向弹簧装配分解')
label(p,384,83,'b','共同导杆轴线与两承压座')
label(p,744,83,'c','探头芯独立回缩')
for x in (362,720):p.line([(x,108),(x,576)],RULE,1.15)
source_view(p,'normal_explode',(62,107,225,371),1.55)
p.line([(175,117),(175,474)],GRAY,1.12,'12 4 2 4',layer='CENTER')
for y,t in [(141,'导杆'),(215,'上弹簧座'),(321,'压簧'),(447,'下弹簧座')]:
    p.line([(193,y-5),(221,y-5)],BLUE,1.1,layer='DIM')
    p.txt(229,y,t,15)
p.txt(68,510,'沿轴向移开零件，便于识读安装顺序。',14.5)
p.txt(68,536,'曲线轮廓取自 V4 分件 STEP。',14.5,color=GRAY)
normal=json.loads((W.parent/'chapters24_review/normal_section.json').read_text())
mm=lambda x,z:(525+x*7.9,152+(94-z)*7.9)
cut_shapes(p,normal,mm)
p.line([mm(0,98),mm(0,53)],GRAY,1.12,'14 4 2 4',layer='CENTER')
# Spring seating planes come from the V4 seats, at z = 64 and z = 88 mm.
yt,yb=mm(0,88)[1],mm(0,64)[1]
for y in (yt,yb):p.line([(561,y),(675,y)],BLUE,1.05,layer='DIM')
inward(p,(668,yt),(668,yb))
p.txt(676,(yt+yb)/2+4,'24',18,bold=True)
p.txt(530,493,'安装长 24 mm',16,anchor='middle',bold=True)
p.txt(530,520,'名义中径 6 mm，线径 0.413 mm',14.4,anchor='middle')
probe=json.loads((CAD.parent/'section.json').read_text())
mp=lambda x,z:(900+x*5.7,183+(38-z)*5.7)
cut_shapes(p,probe,mp)
p.line([mp(0,41),mp(0,5)],GRAY,1.12,'14 4 2 4',layer='CENTER')
p.txt(900,439,'中心探头名义突出 2.522 mm',16,anchor='middle',bold=True)
p.txt(900,467,'名义回缩行程 5.000 mm',16,anchor='middle')
p.txt(900,510,'该压簧与法向缓冲弹簧分属不同支路。',14.5,anchor='middle',color=GRAY)
band(p,618,'标注口径','尺寸来自现有 V4 名义模型。支足独立伸缩属于后续构型，样机标定后再确认刚度与回差。')
p.end()


p=Plate('4-7','V4 螺栓对中连接、串联测力与双导轨台架')
label(p,57,84,'a','拟建台架总装侧视')
# Projected coordinates of the engineering side view are horizontal X, vertical −Z.
lines=json.loads((W/'bench_side.json').read_text())
pts=[z for line in lines for z in line]
lx=min(x for x,y in pts);ry=min(y for x,y in pts)
rx=max(x for x,y in pts);ly=max(y for x,y in pts)
scale=min(940/(rx-lx),307/(ly-ry))
xstart=62+(970-(rx-lx)*scale)/2
ystart=111
def slide(x,z):return (xstart+(x-lx)*scale,ystart+(-z-ry)*scale)
for path in lines:
    p.line([slide(x,-y) for x,y in path],INK,1.53)
p.line([slide(-153,104),slide(261,104)],GRAY,1.1,'12 5 2 5')
p.flow([slide(-129,138),slide(-32,138)])
p.txt(*slide(-129,151),'法向进给 xₙ',16,bold=True)
for xyz,target,t in [
    ((66,76),(360,170),'滑台侧三角筋'),
    ((117,104),(478,127),'串联总反力 N'),
    ((152,114),(626,152),'V4 四孔转接法兰'),
    ((249,104),(883,181),'中心探头 Q 测点'),
]:
    a,b=slide(*xyz);u,v=target
    call(p,[(a,b),(u,v+10),(u+13,v+10)],t,(u+15,v+15))
p.txt(71,448,'总反力沿滑台、支架、测力元件和 V4 法兰传递。加劲筋位于传感器上游。',15,color=GRAY)
label(p,56,498,'b','双导轨与加劲立板')
label(p,537,498,'c','V4 连接面及载荷路径')
source_view(p,'bench_iso',(56,514,447,162),1.32)
p.line([(516,517),(516,666)],RULE,1.1)
cx,cy=630,585
p.circle(cx,cy,53,'#EDF3F6',INK,2)
p.circle(cx,cy,18,'white',INK,1.55)
for x,y in [(cx+28,cy),(cx-28,cy),(cx,cy+28),(cx,cy-28)]:
    p.circle(x,y,4.8,'white',INK,1.35)
p.line([(cx-63,cy),(cx+63,cy)],GRAY,.9,'8 3 2 3')
p.line([(cx,cy-63),(cx,cy+63)],GRAY,.9,'8 3 2 3')
p.txt(711,549,'四孔与 V4 配对',17,bold=True)
p.txt(711,578,'4 × ⌀3.4，孔位半径 14 mm',16)
p.txt(711,607,'中心通孔 ⌀18，为伸出导杆留空',16)
p.txt(711,638,'支架强度、挠度与测力器件由样机复核',15,color=ORANGE)
p.end()
(ART/'索引.json').write_text(json.dumps(figures,ensure_ascii=False,indent=2))

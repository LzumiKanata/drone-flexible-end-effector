from pathlib import Path
import csv, sys
from collections import defaultdict
WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/'v2_figure_review'))
import diagrams as d
d.DEST=WORK

fig=d.Figure('图02_总体技术路线')
fig.box(230,10,490,68,'明确检测头、平台接口与载荷窗口',fill=d.LIGHT,font=24,bold=True)
for x,title,detail in [(10,'载荷分流','四接触、抗滑与姿态判据'),(333,'探头力律','两档突出量、回差与损失'),(656,'结构与标定','关键尺寸、惯量与双路测力')]:
    center=x+143
    fig.line([(475,78),(475,109),(center,109),(center,143)],arrow=True)
    fig.box(x,143,286,81,title+'\n'+detail,font=22)
    fig.line([(center,224),(center,253),(475,253),(475,286)],arrow=True)
fig.box(230,286,490,67,'同工况台架对照｜刚性、单轴、复合柔顺',fill=d.LIGHT,font=23,bold=True)
fig.line([(475,353),(475,385)],arrow=True)
fig.box(323,385,304,102,'测量和模型是否满足\n预先确认的接触判据？',shape='rhombus',font=20)
fig.line([(475,487),(475,537)],arrow=True)
fig.label(487,492,39,31,'是',font=20)
fig.box(230,537,490,67,'记录适用范围、失效工况与接口条件',fill=d.LIGHT,font=23,bold=True)
fig.line([(627,436),(683,436)],arrow=True)
fig.label(636,396,39,31,'否',font=20)
fig.box(683,396,218,80,'核查测量与参数\n保留原工况后复测',font=20)
fig.line([(901,436),(939,436),(939,320),(720,320)],arrow=True,dashed=True)
fig.save()

fig=d.Figure('图08_离散准静态工况')
raw=WORK.parent/'research_v3/results/four_contact_map.csv'
rows=defaultdict(dict)
with raw.open() as stream:
    for row in csv.DictReader(stream):
        rows[row["group"]][float(row["angle_deg"]),float(row["error_mm"])]=row["feasible"]=="True"
origin,step=157,144
for j,group in enumerate(('P0','Q')):
    table=rows[group]
    angles=sorted({a for a,_ in table})
    errors=sorted({e for _,e in table})
    assert len(angles)==25 and len(errors)==51
    assert len({tuple(table[a,e] for e in errors) for a in angles})==1
    y=55+102*j
    fig.label(10,y-18,125,36,group,font=25,bold=True)
    for e in errors:
        ok=table[angles[0],e]
        fig.box(origin+e*step-4.3,y-4.3,8.6,8.6,fill=d.INK if ok else '#FFFFFF',
                shape='ellipse' if ok else 'rhombus')
    last=max(e for e in errors if table[angles[0],e])
    first=min(e for e in errors if not table[angles[0],e])
    fig.label(origin+last*step-81,y-43,80,24,f'{last:.1f}',font=21,align='right')
    fig.label(origin+first*step+4,y+11,78,24,f'{first:.1f}',font=21)
fig.line([(origin,216),(origin+5*step,216)])
for j in range(6):
    x=origin+j*step
    fig.line([(x,216),(x,225)])
    fig.label(x-19,226,38,25,str(j),font=23,align='center')
fig.label(395,260,240,30,'切向定位误差 / mm',font=22,align='center')
for x,ok,lab in ((250,True,'通过节点'),(465,False,'未通过节点')):
    fig.box(x,309,10,10,fill=d.INK if ok else '#FFFFFF',shape='ellipse' if ok else 'rhombus')
    fig.label(x+17,300,137,28,lab,font=20)
fig.label(650,300,223,28,'采样间隔 0.1 mm',font=20)
fig.save()

fig=d.Figure('图04_载荷分流与抗滑判据')
fig.box(16,133,168,82,'总法向反力<br>N',fill=d.LIGHT,bold=True)
fig.line([(184,174),(219,174)])
for y,branch,capacity in [
    (46,'三足支撑支路<br>Σ fᵢ = N − Q','足端摩擦容量<br>C<sub>f</sub> = μ<sub>f</sub>(N − Q)'),
    (220,'中心探头支路<br>探头力 Q','探头摩擦容量<br>C<sub>q</sub> = μ<sub>q</sub>Q')]:
    fig.box(253,y,242,82,branch,font=23)
    fig.box(554,y,255,82,capacity,font=23)
    fig.line([(219,174),(219,y+41),(253,y+41)],arrow=True)
    fig.line([(495,y+41),(554,y+41)],arrow=True)
    fig.line([(809,y+41),(852,y+41),(852,174)])
fig.line([(852,174),(896,174)],arrow=True)
fig.box(896,133,165,82,'总摩擦容量<br>C = C<sub>f</sub> + C<sub>q</sub>',fill=d.LIGHT,font=22,bold=True)
fig.save()

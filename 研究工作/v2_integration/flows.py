from pathlib import Path
import sys
from collections import defaultdict
from xml.etree import ElementTree as ET

W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent/'v2_figure_review'))
import diagrams
diagrams.DEST=W

class Flow(diagrams.Figure):
    def __init__(self,name):
        super().__init__(name)
        self.nodes={}
        self.edges=defaultdict(list)
    def node(self,key,x,y,w,h,label,kind='process',accent=False):
        shape={'process':'rounded=0','start':'rounded=1;arcSize=50','end':'rounded=1;arcSize=50','decision':'rhombus'}[kind]
        self.box(x,y,w,h,label,fill='#FFF4E8' if accent else ('#EAF3FA' if kind!='process' else '#FFFFFF'),
                 stroke='#8A4F25' if accent else '#26475B',shape=shape,font=21 if kind=='decision' else 23)
        self.nodes[key]=(str(self.count),kind)
    def edge(self,a,b,label='',via=(),exit='0.5,1',entry='0.5,0'):
        x,y=exit.split(','); X,Y=entry.split(',')
        style=(f'edgeStyle=orthogonalEdgeStyle;rounded=0;endArrow=block;endFill=1;strokeColor=#344651;strokeWidth=1.8;'
               f'html=1;fontFamily=PingFang SC;fontSize=20;labelBackgroundColor=#FFFFFF;'
               f'exitX={x};exitY={y};entryX={X};entryY={Y};')
        cell=self.cell(value=label,edge='1',source=self.nodes[a][0],target=self.nodes[b][0],style=style)
        geo=ET.SubElement(cell,'mxGeometry',relative='1',attrib={'as':'geometry'})
        if via:
            points=ET.SubElement(geo,'Array',attrib={'as':'points'})
            for px,py in via:
                ET.SubElement(points,'mxPoint',x=str(px),y=str(py))
        self.edges[a].append((b,label))
    def save(self):
        start,=[k for k,(_,kind) in self.nodes.items() if kind=='start']
        seen={start}
        queue=[start]
        while queue:
            for dest,_ in self.edges[queue.pop(0)]:
                if dest not in seen:
                    seen.add(dest);queue.append(dest)
        assert seen==self.nodes.keys()
        for key,(_,kind) in self.nodes.items():
            if kind=='decision':
                assert sorted(label for _,label in self.edges[key])==['否','是']
            if kind=='end':
                assert not self.edges[key]
            else:
                assert self.edges[key]
        super().save()

f=Flow('图02_技术路线与判据')
f.node('start',360,8,290,50,'启动研究','start')
f.node('spec',329,83,352,54,'确认接口与接触载荷窗口')
for k,x,label in [('force',20,'四接触与载荷分流'),('law',376,'探头力律与公差'),('cad',732,'机构设计与单元标定')]:
    f.node(k,x,187,258,58,label)
f.node('test',304,294,400,58,'同场景对照｜刚性、单轴、复合柔顺')
f.node('judge',345,387,320,123,'接触指标满足\n预试判据？','decision')
f.node('retry',760,422,216,58,'核查参数并复测',accent=True)
f.node('save',339,554,331,54,'归档适用边界与失败记录')
f.node('end',355,641,300,50,'完成台架阶段','end')
f.edge('start','spec')
for key,j in [('force','0.15'),('law','0.5'),('cad','0.85')]:
    f.edge('spec',key,exit=f'{j},1')
    f.edge(key,'test',entry=f'{j},0')
f.edge('test','judge')
f.edge('judge','save','是')
f.edge('judge','retry','否',exit='1,0.5',entry='0,0.5')
f.edge('retry','test',via=((868,322),),exit='0.5,0',entry='1,0.5')
f.edge('save','end')
f.save()

f=Flow('图18_试验与异常处置')
f.node('start',352,12,260,54,'开始单次试验','start')
f.node('check',320,95,324,56,'调零、校准及同步核对')
f.node('run',320,181,324,56,'按共同工况进给和采集')
f.node('fault',328,272,308,119,'发生过载、触限\n或测量异常？','decision')
f.node('stop',715,302,266,59,'停机，保留原始记录',accent=True)
f.node('abnormal',715,407,266,56,'结束异常试次','end',accent=True)
f.node('analyse',320,429,324,54,'按统一窗口计算配对指标')
f.node('archive',320,517,324,54,'归档数据、失效与参数版本')
f.node('end',352,608,260,54,'完成本次试验','end')
f.edge('start','check');f.edge('check','run');f.edge('run','fault')
f.edge('fault','stop','是',exit='1,0.5',entry='0,0.5')
f.edge('stop','abnormal')
f.edge('fault','analyse','否');f.edge('analyse','archive');f.edge('archive','end')
f.save()

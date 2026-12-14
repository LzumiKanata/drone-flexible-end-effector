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

f=Flow('图02_完整技术路线')
f.node('start',390,6,310,44,'明确桥梁壁面接触检测任务','start')
f.node('input',267,73,556,62,'确认壁板、载荷窗口及平台接口\n冻结对照工况、输入假设和编号')
f.edge("start","input")
tracks=[
 ('a',12,['四接触与支撑载荷\n建立三足—探头平衡','活动集判定与联合筛选\n扫描姿态、偏差、摩擦与重力','输出支撑判据\n分流载荷、抗滑边界、失效']),
 ('b',380,['探头力律与装配容差\n线性芯对照低斜率目标','两档突出量 × 两种力律\n复核回差、传动损失与惯量','输出探头判据\n力窗、峰值与突出量范围']),
 ('c',748,['参数化结构与可换探头芯\n保留缓冲、双切向及双轴倾转','复核同版CAD与质量参数\n标定刚度、行程与双路力','输出台架条件\n对照件、测量方案与标定']),
]
for branch,x,labels in tracks:
    for i,(y,label) in enumerate(zip((177,279,381),labels)):
        f.node(f'{branch}{i}',x,y,330,72,label,accent=False)
        if i:
            f.edge(f'{branch}{i-1}',f'{branch}{i}')
f.node('test',205,502,680,66,'同条件台架对照｜刚性、单轴弹性、复合柔顺\n27种核心组合各10次，另设不少于30次边界试验')
for key,t in zip(('a','b','c'),('0.13','0.50','0.87')):
    f.edge('input',key+'0',exit=t+',1')
    f.edge(key+'2','test',entry=t+',0')
f.node('compare',213,607,664,64,'比较总力峰值、稳定探头力、倾角、漂移及足端状态\n保留配对结果、失败工况和不确定度')
f.edge('test','compare')
f.node('gate',360,711,370,119,'载荷与测量质量\n满足预试判据？','decision')
f.edge('compare','gate')
f.node('fix',790,735,289,76,'复核时标、摩擦与惯量\n修正参数后配对复测',accent=True)
f.edge('gate','fix','否',exit='1,0.5',entry='0,0.5')
f.edge('fix','test',exit='0.5,0',entry='1,0.5',via=((934,535),))
f.node('report',358,866,374,52,'归档适用边界与装机前核查条件','end')
f.edge('gate','report','是')
f.save()

f=Flow('图18_完整台架试验流程')
f.node('start',391,8,316,44,'载入本次工况及阈值版本','start')
f.node('prepare',327,77,444,65,'空载调零、核对触发及通道同步\n登记壁板、介质、速度和初始姿态')
f.node('ready',359,176,380,115,'校准与采集条件\n符合预试要求？','decision')
f.edge('start','prepare')
f.edge('prepare','ready')
f.node('cal',832,197,258,70,'停止启动\n检查量程、零漂与时标',accent=True)
f.edge('ready','cal','否',exit='1,0.5',entry='0,0.5')
f.edge('cal','prepare',exit='0.5,0',entry='1,0.5',via=((961,109),))
f.node('run',327,325,444,70,'进给，采集双路力、位姿与足端\n按力越阈与压缩变化标记初触')
f.edge('ready','run','是')
f.node('fault',357,433,384,120,'是否过载、触限、\n饱和、失步或缺测？','decision')
f.edge('run','fault')
f.node('stop',6,460,288,68,'停机卸载，保存原始日志\n按表4记录异常与时刻',accent=True)
f.edge('fault','stop','是',exit='0,0.5',entry='1,0.5')
f.node('close',13,571,273,62,'结束异常试次\n复核后另编试次复测','end',accent=True)
f.edge('stop','close')
f.node('align',326,592,446,59,'按倾角及三足接触顺序识别贴合')
f.edge('fault','align','否')
f.node('hold',340,692,418,140,'双力入窗、倾角与漂移达标，\n三足接触持续达标？','decision')
f.edge('align','hold')
f.node('fail',838,715,250,92,'标记未稳、滑移或离壁\n观测不足记为待复核',accent=True)
f.edge('hold','fail','否',exit='1,0.5',entry='0,0.5')
f.node('metric',326,868,446,65,'提取峰值与有效稳持指标\n逐次保存原始、处理后数据与工况编号')
f.edge('hold','metric','是')
f.edge('fail','metric',exit='0.5,1',entry='1,0.5',via=((963,900),))
f.node('end',390,968,318,54,'归档有效、失败或待复核试次','end')
f.edge('metric','end')
f.save()

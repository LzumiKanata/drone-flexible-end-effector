from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree

OUT=Path(__file__).resolve().parent/'figures'
FONT='fontFamily=PingFang SC;fontSize=19;fontColor=#1E3142;whiteSpace=wrap;html=1;'
BORDER='#486071'
LIGHT='#F0F5F7'
WARNING='#F8EFE5'
INK='#364C5B'
class Flow:
    def __init__(self,name):
        self.doc=Element('mxfile',{'host':'app.diagrams.net'})
        diagram=SubElement(self.doc,'diagram',{'id':name,'name':name})
        model=SubElement(diagram,'mxGraphModel',{'page':'1','pageScale':'1','pageWidth':'1080','pageHeight':'750','grid':'0','background':'#FFFFFF'})
        self.root=SubElement(model,'root')
        SubElement(self.root,'mxCell',{'id':'0'})
        SubElement(self.root,'mxCell',{'id':'1','parent':'0'})
        self.n=1
        self.name=name
    def cell(self,key,label,x,y,w,h,style):
        node=SubElement(self.root,'mxCell',{'id':key,'parent':'1','vertex':'1','value':label,'style':FONT+style})
        SubElement(node,'mxGeometry',{'x':str(x),'y':str(y),'width':str(w),'height':str(h),'as':'geometry'})
    def title(self,label):
        self.cell('header',label,26,10,1030,44,'text;align=left;fontSize=27;fontStyle=1;')
    def block(self,key,name,detail,x,y,w,h,shape='step'):
        labels=f'<b>{name}</b><br>{detail}' if detail else name
        styles={
          'step':f'rounded=0;fillColor={LIGHT};',
          'input':f'shape=parallelogram;perimeter=parallelogramPerimeter;size=0.12;fillColor={LIGHT};',
          'end':'rounded=1;arcSize=55;fillColor=#DFEAF1;',
          'decision':f'rhombus;perimeter=rhombusPerimeter;fillColor={WARNING};',
          'warning':f'rounded=0;fillColor={WARNING};',
        }[shape]
        self.cell(key,labels,x,y,w,h,styles+f'strokeWidth=1.6;strokeColor={BORDER};spacing=4;')
    def edge(self,a,b,label='',exit=(.5,1),entry=(.5,0),via=(),dash=False):
        self.n+=1
        coords=f'exitX={exit[0]};exitY={exit[1]};entryX={entry[0]};entryY={entry[1]};exitDx=0;exitDy=0;entryDx=0;entryDy=0;'
        style=f'edgeStyle=orthogonalEdgeStyle;rounded=0;strokeColor={INK};strokeWidth=1.8;endArrow=block;endFill=1;fontFamily=PingFang SC;fontSize=17;fontColor=#233749;labelBackgroundColor=#FFFFFF;html=1;'+coords
        if dash: style+='dashed=1;dashPattern=6 4;'
        node=SubElement(self.root,'mxCell',{'id':f'e{self.n}','edge':'1','parent':'1','source':a,'target':b,'value':label,'style':style})
        geometry=SubElement(node,'mxGeometry',{'relative':'1','as':'geometry'})
        if via:
            points=SubElement(geometry,'Array',{'as':'points'})
            for x,y in via: SubElement(points,'mxPoint',{'x':str(x),'y':str(y)})
    def save(self):
        ElementTree(self.doc).write(OUT/f'{self.name}.drawio',encoding='utf-8',xml_declaration=True)

f=Flow('图4-1')
f.cell('header','总体技术路线与阶段验收',32,8,1036,61,'text;align=left;fontSize=27;fontStyle=1;')
f.block('input','任务输入与适用边界','桥侧立面、桥墩曲面与箱梁内壁<br>壁面倾角／曲率、探头检测力窗、平台接口与净空',80,79,940,128,'input')
f.block('common','建立共同对照基准','统一探头、壁板、接近方向、坐标系与采样时标<br>冻结所用构型、工况编号及数据记录方式',80,256,940,118)
f.block('m1','4.2  柔顺末端设计','建立四接触模型<br>核对支足分流与限位<br>筛选刚度、行程与回差',32,434,320,156)
f.block('s1','4.3  感知与分配','同步采集总力与探头力<br>补偿零点及位姿偏差<br>统一各力矩参考点',390,434,320,156)
f.block('a1','4.4  近壁补偿','分别识别侧壁与顶壁<br>标定自由空间推力<br>复核多壁组合条件',748,434,320,156)
f.block('m2','输出结构参数','列出预紧量与实测行程<br>保留偏载、离壁和触限<br>明确支足失效边界',32,644,320,159)
f.block('s2','输出状态与约束','区分初触、稳持和滑移<br>核查推力幅值与变化率<br>标记缺测与分配不可行',390,644,320,159)
f.block('a2','输出气动与退出规则','核查抗滑、姿态与余量<br>预警时卸载和重对准<br>达到安全边界时回撤',748,644,320,159)
f.block('test','4.5  同工况集成验证','先完成静态标定与低速预试，再开展核心动态接触对照<br>三类末端 × 三档接近速度 × 三档壁面姿态 × 每组合 10 次<br>同步记录总反力峰值、探头稳持力、姿态、滑移与失效原因',80,866,940,167)
f.block('judge','标定与台架<br>判据通过？','',380,1095,340,154,'decision')
f.block('rework','登记并复核','定位失效环节<br>修订后同工况复测',785,1110,283,123,'warning')
f.block('pass','归档台架证据','记录可用工况、失败边界、标定参数及原始波形',200,1308,700,118)
f.block('flight','核查装机并进入后续验证','重核质量、重心、桨盘净空和可用推力，再安排飞行验证',90,1485,920,107,'end')
f.cell('caption','图 4-1  多模块柔顺末端与稳定接触的总体实现路线',25,1601,1050,42,'text;align=center;fontSize=20;')
f.edge('input','common')
for k,cx,entry in [('m',192,.28),('s',550,.5),('a',908,.72)]:
    start=80+940*entry
    f.edge('common',k+'1',exit=(entry,1),via=[(start,401),(cx,401)] if cx!=550 else ())
    f.edge(k+'1',k+'2')
    f.edge(k+'2','test',entry=(entry,0),via=[(cx,833),(start,833)] if cx!=550 else ())
f.edge('test','judge')
f.edge('judge','pass','是')
f.edge('judge','rework','否',exit=(1,.5),entry=(0,.5))
f.edge('rework','test','',exit=(1,.5),entry=(1,.64),via=[(1090,1171.5),(1090,972.88)],dash=True)
f.edge('pass','flight')
f.save()

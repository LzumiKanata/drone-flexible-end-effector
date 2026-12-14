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
f.title('总体技术路线与阶段验收')
f.block('input','任务输入与共同条件','壁面倾角／曲率、探头力窗、平台安装约束',265,62,570,66,'input')
f.block('m1','4.2  柔顺末端设计','建立四接触与空间柔度模型<br>比较刚度、行程和回差',30,167,320,86)
f.block('s1','4.3  感知与推力分配','同步采集总力、探头力及位姿<br>标定坐标、零点和时间基准',390,167,320,86)
f.block('a1','4.4  近壁气动与控制','区分侧壁、顶壁与多壁条件<br>标定自由空间与近壁推力',750,167,320,86)
f.block('m2','结构参数与承载条件','输出预紧、限位及三足分流<br>保留偏载、脱离与触限工况',30,284,320,87)
f.block('s2','状态判据与分配约束','识别初触、稳持、滑移<br>检查推力幅值和变化率',390,284,320,87)
f.block('a2','前馈修正与退出条件','计算力、抗滑与行程裕度<br>按阈值重对准或卸载回撤',750,284,320,87)
f.block('test','4.5  同工况集成验证','三类末端 × 三档速度 × 三档姿态；每组合计划重复 10 次<br>同步记录冲击峰值、稳持力、姿态、滑移及失效原因',205,416,690,95)
f.block('judge','标定与台架<br>判据通过？','',414,552,272,100,'decision')
f.block('rework','登记失败并定位原因','按结构、测量或控制回查',790,568.5,280,67,'warning')
f.block('archive','归档台架边界并核查装机条件','台架结论与后续飞行验证分别记录',300,694,500,62,'end')
for k,cx,ex in [('m',190,.23),('s',550,.5),('a',910,.77)]:
    x=265+570*ex
    f.edge('input',k+'1',exit=(ex,1),via=[(x,147),(cx,147)] if cx!=550 else ())
    f.edge(k+'1',k+'2')
    target={'m':.26,'s':.5,'a':.74}[k]
    f.edge(k+'2','test',entry=(target,0),via=[(cx,393),(205+690*target,393)] if cx!=550 else ())
f.edge('test','judge')
f.edge('judge','archive','是')
f.edge('judge','rework','否',exit=(1,.5),entry=(0,.5))
f.edge('rework','test','修订后复测',exit=(.5,0),entry=(1,.53),via=[(930,466)],dash=True)
f.cell('caption','图 4-1  多模块柔顺末端与稳定接触的总体实现路线',26,770,1030,35,'text;align=left;fontSize=20;')
f.save()

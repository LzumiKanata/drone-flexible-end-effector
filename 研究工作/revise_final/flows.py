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
f.title('图 4-1  总体实现路线')
f.block('input','任务与参数','壁面几何、探头检测力窗、平台约束',306,70,488,68,'input')
f.block('mechanical','柔顺末端','支足载荷、探头行程<br>偏载与抗滑边界',30,195,320,113)
f.block('sensing','状态估计与分配','双力同步、足端状态<br>推力幅值与变化率约束',390,195,320,113)
f.block('aero','近壁气动与控制','自由空间基准、近壁修正<br>稳定裕度与回撤',750,195,320,113)
f.block('test','集成与同工况对照','三类末端、三档速度、三档姿态<br>记录峰值、稳持、漂移、失效',300,367,500,91)
f.block('judge','达到阶段<br>验收条件？','',425,498,250,107,'decision')
f.block('archive','归档并评估装机','保留工况边界及失败记录',340,649,420,62,'end')
f.block('rework','回查失败原因','复核结构、标定、控制约束',814,522,260,74,'warning')
for name,x,ex,in_x in [('mechanical',190,.25,.2),('sensing',550,.5,.5),('aero',910,.75,.8)]:
    f.edge('input',name,exit=(ex,1),via=[(306+488*ex,162),(x,162)] if x!=550 else ())
    f.edge(name,'test',entry=(in_x,0),via=[(x,337),(300+500*in_x,337)] if x!=550 else ())
f.edge('test','judge');f.edge('judge','archive','是')
f.edge('judge','rework','否',exit=(1,.5),entry=(0,.5))
f.edge('rework','test','修订后复测',exit=(.5,0),entry=(1,.55),via=[(944,417)],dash=True)
f.save()

f=Flow('图4-4')
f.title('图 4-4  接触状态估计与旋翼分配')
f.block('input','同步输入','测力、倾角、位移、壁距',36,73,316,71,'input')
f.block('cal','校准与坐标汇聚','零点、重力、力矩参考点',390,73,322,71)
f.block('check','数据有效且<br>法向受载？','',800,65,242,88,'decision')
f.block('idle','待接触或待复核','未起触时等待；失效时降级',766,223,312,77,'warning')
f.block('state','估计接触状态','力与行程、足端承载、姿态<br>阈值、持续时间、滞回',380,209,342,105)
f.block('target','生成目标合力／矩','姿态需求、接触需求、气动前馈',36,209,300,105)
f.block('qp','受约束推力分配','幅值、变化率与可达性',36,366,300,79)
f.block('feas','分配结果<br>可行？','',422,348,260,104,'decision')
f.block('fallback','卸载与回撤','保留饱和、异常状态和时标',768,361,308,84,'warning')
f.block('action','执行并采样','反馈至下一周期',380,512,344,76,'end')
f.edge('input','cal',exit=(1,.5),entry=(0,.5))
f.edge('cal','check',exit=(1,.5),entry=(0,.5))
f.edge('check','idle','否')
f.edge('idle','fallback','受载时失效',dash=True)
f.edge('check','state','是',exit=(.25,.75),entry=(.7,0),via=[(860,181),(619,181)])
f.edge('state','target',exit=(0,.5),entry=(1,.5))
f.edge('target','qp')
f.edge('qp','feas',exit=(1,.5),entry=(0,.5))
f.edge('feas','fallback','否',exit=(1,.5),entry=(0,.5))
f.edge('feas','action','是')
f.edge('action','input',exit=(0,.5),entry=(0,.5),via=[(12,550),(12,109)],dash=True)
f.save()

f=Flow('图4-5')
f.title('图 4-5  近壁修正与稳定状态决策')
f.block('input','输入与基准','壁距、姿态、自由空间推力',354,66,392,63,'input')
f.block('estimate','修正和观测','查表前馈与扰动残差；超出标定范围时标记',292,170,516,71)
f.block('margin','计算各项可用裕度','探头力、行程、抗滑、倾角和推力余量',292,276,516,75)
f.block('safe','低于安全<br>阈值？','',431,383,240,95,'decision')
f.block('warn','低于预警<br>阈值？','',431,514,240,95,'decision')
f.block('exit','卸载并回撤','记录触发源与退离条件',775,390,288,78,'warning')
f.block('reduce','降低载荷并重对准','复查姿态、承载与分配余量',37,522,292,77,'warning')
f.block('steady','维持稳定接触','继续监测并记录检测时窗',378,655,344,62,'end')
f.edge('input','estimate');f.edge('estimate','margin');f.edge('margin','safe')
f.edge('safe','exit','是',exit=(1,.5),entry=(0,.5));f.edge('safe','warn','否')
f.edge('warn','reduce','是',exit=(0,.5),entry=(1,.5));f.edge('warn','steady','否')
f.edge('reduce','margin','恢复后复核',exit=(.5,0),entry=(0,.5),via=[(182,314)],dash=True)
f.edge('steady','margin','持续反馈',exit=(1,.5),entry=(1,.5),via=[(1085,686),(1085,313)],dash=True)
f.save()

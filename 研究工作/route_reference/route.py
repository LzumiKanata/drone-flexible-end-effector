"""Editable full-page research route for LibreOffice Draw."""
from pathlib import Path
from math import hypot
from xml.etree import ElementTree as ET

output = Path(__file__).resolve().parent / 'figures'
namespaces = {
    'office':'urn:oasis:names:tc:opendocument:xmlns:office:1.0',
    'style':'urn:oasis:names:tc:opendocument:xmlns:style:1.0',
    'draw':'urn:oasis:names:tc:opendocument:xmlns:drawing:1.0',
    'text':'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
    'svg':'urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0',
    'fo':'urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0',
}
for prefix,uri in namespaces.items():
    ET.register_namespace(prefix,uri)

def q(name):
    prefix,key=name.split(':')
    return f'{{{namespaces[prefix]}}}{key}'

def node(parent, tag, **attributes):
    values={}
    for key,value in attributes.items():
        prefix,local=key.split('_',1)
        values[q(prefix+':'+local.replace('_','-'))]=str(value)
    return ET.Element(q(tag),values) if parent is None else ET.SubElement(parent,q(tag),values)

def cm(points):
    return f'{points/40:.4f}cm'

doc=node(None,'office:document',office_mimetype='application/vnd.oasis.opendocument.graphics',office_version='1.3')
node(doc,'office:styles')
auto=node(doc,'office:automatic-styles')
setup=node(auto,'style:page-layout',style_name='Layout')
node(setup,'style:page-layout-properties',fo_page_width=cm(1100),fo_page_height=cm(1650),fo_margin='0cm',style_print_orientation='portrait')
masters=node(doc,'office:master-styles')
node(masters,'style:master-page',style_name='Master',style_page_layout_name='Layout')
page=node(node(node(doc,'office:body'),'office:drawing'),'draw:page',draw_name='总体实现路线图',draw_master_page_name='Master')

def graphic(name, fill=None, stroke=None, width=.04):
    s=node(auto,'style:style',style_name=name,style_family='graphic')
    args={'draw_fill':'solid' if fill else 'none','draw_stroke':'solid' if stroke else 'none',
          'draw_textarea_vertical_align':'middle','fo_padding':'0cm'}
    if fill:
        args['draw_fill_color']=fill
    if stroke:
        args.update(svg_stroke_color=stroke,svg_stroke_width=f'{width}cm')
    node(s,'style:graphic-properties',**args)

ink='#283D4B'
quiet='#49606C'
muted='#75542F'
edge='#4C6472'
graphic('Rule',stroke='#8A9CA6',width=.027)
graphic('Edge',stroke=edge)
graphic('Feedback',stroke='#92713D',width=.031)
graphic('Arrow',fill=edge)
graphic('ArrowFeedback',fill='#92713D')
graphic('Transparent')
graphic('Group',fill='#F6F9FA',stroke='#B3C0C6',width=.026)
graphic('Stage',fill='#EAF1F4',stroke='#869CA8',width=.041)
graphic('Primary',fill='#E5EEF4',stroke='#7894A6')
graphic('White',fill='#FFFFFF',stroke='#879DA7')
graphic('Blue',fill='#E5EDF5')
graphic('Green',fill='#E1EFEA')
graphic('Ochre',fill='#F5EBDD')
graphic('Warm',fill='#FAF3E7',stroke='#9D815A')
graphic('Boundary',fill='#DFEBEB',stroke='#7D999B')

def text_style(name,size,weight,align='center',color=ink):
    s=node(auto,'style:style',style_name=name,style_family='paragraph')
    node(s,'style:paragraph-properties',fo_text_align=align,fo_margin='0cm',fo_line_height='102%')
    font='PingFang SC' if weight=='bold' else 'Songti SC'
    node(s,'style:text-properties',fo_font_size=f'{size}pt',style_font_size_asian=f'{size}pt',
         fo_font_family=font,style_font_family_asian=font,fo_font_weight=weight,style_font_weight_asian=weight,fo_color=color)

for args in [
    ('Title',35,'bold','left'),('Subtitle',18,'normal','left',quiet),
    ('Major',23,'bold'),('Header',20,'bold'),('TaskHead',17,'bold'),('Label',15.5,'bold'),
    ('Body',16,'normal'),('Small',15,'normal','center',quiet),
    ('Output',17,'bold','center',quiet),('MinorLeft',17,'normal','left',quiet),
    ('Caption',19,'bold'),('Loop',15,'bold','center',muted)
]:
    text_style(*args)

def rectangle(x,y,w,h,style,radius=0):
    attrs=dict(draw_style_name=style,svg_x=cm(x),svg_y=cm(y),svg_width=cm(w),svg_height=cm(h))
    if radius:
        attrs['draw_corner_radius']=cm(radius)
    node(page,'draw:rect',**attrs)

def wording(x,y,w,h,lines):
    frame=node(page,'draw:frame',draw_style_name='Transparent',svg_x=cm(x),svg_y=cm(y),svg_width=cm(w),svg_height=cm(h))
    box=node(frame,'draw:text-box')
    for value,style in lines:
        node(box,'text:p',text_style_name=style).text=value

def segment(a,b,style='Edge'):
    node(page,'draw:line',draw_style_name=style,svg_x1=cm(a[0]),svg_y1=cm(a[1]),svg_x2=cm(b[0]),svg_y2=cm(b[1]))

def tip(a,b,style):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    ux,uy=dx/length,dy/length
    points=[b,(b[0]-12*ux-5*uy,b[1]-12*uy+5*ux),(b[0]-12*ux+5*uy,b[1]-12*uy-5*ux)]
    x=min(x for x,y in points)
    y=min(y for x,y in points)
    w=max(u for u,v in points)-x
    h=max(v for u,v in points)-y
    node(page,'draw:polygon',draw_style_name=style,svg_x=cm(x),svg_y=cm(y),svg_width=cm(w),svg_height=cm(h),
         svg_viewBox=f'0 0 {round(w*10)} {round(h*10)}',draw_points=' '.join(f'{round((u-x)*10)},{round((v-y)*10)}' for u,v in points))

def connector(*points,arrow=True,feedback=False):
    for a,b in zip(points,points[1:]):
        if feedback:
            dx,dy=b[0]-a[0],b[1]-a[1]
            length=hypot(dx,dy)
            for start in range(0,round(length),15):
                t0=start/length
                t1=min((start+9)/length,1)
                segment((a[0]+t0*dx,a[1]+t0*dy),(a[0]+t1*dx,a[1]+t1*dy),'Feedback')
        else:
            segment(a,b)
    if arrow:
        tip(points[-2],points[-1],'ArrowFeedback' if feedback else 'Arrow')

def block(x,y,w,h,heading,detail=(),style='White',head='Header'):
    rectangle(x,y,w,h,style,7)
    wording(x+8,y+2,w-16,h-4,[(heading,head),*((line,'Body') for line in detail)])

def target(x,meaning,outcome):
    y=284
    rectangle(x,y,278,108,'White',7)
    wording(x+6,y+7,266,43,[(meaning,'Small')])
    segment((x+16,y+53),(x+262,y+53),'Rule')
    wording(x+6,y+56,266,45,[(outcome,'TaskHead')])

def task(x,heading,top,lines,outcome):
    y=450
    rectangle(x,y,278,229,'White',7)
    rectangle(x+2,y+2,274,56,top)
    wording(x+9,y+2,260,56,[(heading,'TaskHead')])
    wording(x+8,y+62,262,105,[(s,'Body') for s in lines])
    segment((x+14,y+171),(x+264,y+171),'Rule')
    wording(x+9,y+175,260,46,[(outcome,'Output')])

# Stage spine and shared task background
rectangle(159,425,909,405,'Group',10)
segment((83,191),(83,1483),'Rule')
for center in (191,338,564,915,1210,1483):
    connector((146,center),(171,center))

wording(22,3,1056,54,[('总体实现路线图','Title')])
wording(24,63,1048,38,[('无人机桥梁壁面检测被动柔顺末端设计与稳定性研究','Subtitle')])
segment((24,112),(1059,112),'Rule')

# Research objective, alternatives and task inputs.
for label,cy in [('研究目标',191),('意义目标',338),('核心任务',564),('台架对照',915),('模型复核',1210),('预期成果',1483)]:
    rectangle(21,cy-35,125,70,'Stage',7)
    wording(23,cy-34,121,68,[(label,'Label')])

block(173,143,886,96,'建立三足支撑与中心探头协同的柔顺末端',
      ('用同工况试验划定稳定接触的适用范围',),'Primary','Major')
xs=[173,477,781]
centers=[312,616,920]
connector((616,239),(616,262),(312,262),(312,284))
connector((616,262),(616,284))
connector((616,262),(920,262),(920,284))

for x,meaning,outcome in zip(xs,
    ['明确支足与探头载荷分配','明确测力与状态判定依据','明确近壁可控接触范围'],
    ['确定结构参数','建立感知判据','核查近壁控制']):
    target(x,meaning,outcome)

for x,cx,heading,tint,lines,result in zip(xs,centers,
    ['任务一｜柔顺设计','任务二｜感知与分配','任务三｜近壁补偿'],
    ['Blue','Green','Ochre'],
    [('建立四接触与柔度模型','比较线性与近恒力探头','核查行程、偏载与触限'),
     ('同步采集总力、探头力','识别初触、稳持与滑移','核查推力及变化率限制'),
     ('标定侧壁、顶壁的推力','复核多壁组合条件','定义预警、卸载与回撤')],
    ['输出载荷和抗滑判据','输出状态与分配约束','输出补偿和退出规则']):
    connector((cx,392),(cx,450))
    task(x,heading,tint,lines,result)

connector((312,679),(312,707),(616,707),arrow=False)
connector((920,679),(920,707),(616,707),arrow=False)
connector((616,679),(616,733))
block(173,733,886,82,'汇合结构参数、状态判据和控制约束',
      ('统一探头、壁板、工况编号与采样时标',),'Primary')

# Test sequence and comparison matrix.
connector((616,815),(616,842),(312,842),(312,866))
for x,heading,notes in zip(xs,['接近','初触','稳持'],
    [('统一速度和初始姿态',),('记录冲击峰值与行程',),('探头力、漂移与离壁',)]):
    block(x,866,278,97,heading,notes)
connector((451,915),(477,915))
connector((755,915),(781,915))
connector((920,963),(920,1008))
block(173,1008,886,95,'刚性、单轴弹性与多模块柔顺末端同工况对照',
      ('三类末端 × 三档速度 × 三档姿态 × 每组合 10 次，计划 270 次',),'Primary','Major')

# Reproduce the measurement check and return path as a dedicated branch.
connector((616,1103),(616,1127),(401,1127),(401,1156))
block(173,1156,456,108,'比对试验与模型',
      ('核对冲击峰值、稳持力及足端状态',))
block(710,1156,349,108,'修正参数并复测',
      ('检查标定、同步与预紧',),'Warm')
connector((629,1210),(710,1210),feedback=True)
wording(633,1172,72,30,[('偏差','Loop')])
connector((1059,1210),(1085,1210),(1085,773),(1059,773),feedback=True)
connector((401,1264),(401,1289),(616,1289),(616,1319))
block(173,1319,886,64,'明确适用工况与失效边界',style='Boundary',head='Major')

connector((616,1383),(616,1406),(312,1406),(312,1434))
connector((616,1406),(616,1434))
connector((616,1406),(920,1406),(920,1434))
for x,heading,notes in zip(xs,['设计方法','样机与图纸','试验与报告'],
    [('参数区间、力律与容差',),('末端、对照件与接口',),('原始数据、失效与模型',)]):
    block(x,1434,278,100,heading,notes)
wording(177,1545,880,41,[('后续｜核查平台接口、桨盘净空与推力余量后，再安排飞行验证。','MinorLeft')])
segment((22,1600),(1059,1600),'Rule')
wording(22,1607,1037,36,[('图 4-1  总体实现路线图','Caption')])

ET.ElementTree(doc).write(output/'图4-1.fodg',encoding='utf-8',xml_declaration=True)

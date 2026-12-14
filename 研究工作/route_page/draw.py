"""Build editable LibreOffice Draw objects from the flowchart layout."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re
from html import unescape

folder=Path(__file__).resolve().parent/'figures'
ns={
'office':'urn:oasis:names:tc:opendocument:xmlns:office:1.0','style':'urn:oasis:names:tc:opendocument:xmlns:style:1.0',
'draw':'urn:oasis:names:tc:opendocument:xmlns:drawing:1.0','text':'urn:oasis:names:tc:opendocument:xmlns:text:1.0',
'svg':'urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0','fo':'urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0',
}
for k,v in ns.items(): ET.register_namespace(k,v)
def q(x):
    p,k=x.split(':')
    return f'{{{ns[p]}}}{k}'
def obj(parent,name,**attrs):
    values={q(k.split('_',1)[0]+':'+k.split('_',1)[1].replace('_','-')):str(v) for k,v in attrs.items()}
    n=ET.Element(q(name),values) if parent is None else ET.SubElement(parent,q(name),values)
    return n
def cm(x):return f'{x/40:.4f}cm'

for path in sorted(folder.glob('*.drawio')):
    mx=ET.parse(path)
    cells=mx.findall('./diagram/mxGraphModel/root/mxCell')
    root=obj(None,'office:document',office_mimetype='application/vnd.oasis.opendocument.graphics',office_version='1.3')
    common=obj(root,'office:styles')
    obj(common,'draw:marker',draw_name='Arrow',svg_viewBox='0 0 100 100',svg_d='M0 0 L100 50 L0 100 Z')
    auto=obj(root,'office:automatic-styles')
    page_layout=obj(auto,'style:page-layout',style_name='Layout')
    height=max(float(c.find('mxGeometry').get('y'))+float(c.find('mxGeometry').get('height')) for c in cells if c.get('vertex'))+8
    obj(page_layout,'style:page-layout-properties',fo_page_width=cm(1100),fo_page_height=cm(height),fo_margin='0cm',style_print_orientation='landscape')
    masters=obj(root,'office:master-styles')
    obj(masters,'style:master-page',style_name='Master',style_page_layout_name='Layout')
    body=obj(root,'office:body')
    page=obj(obj(body,'office:drawing'),'draw:page',draw_name=path.stem,draw_master_page_name='Master')
    for name,fill in [('normal','#F0F5F7'),('decision','#F8EFE5'),('end','#DFEAF1'),('label','none'),('edge','none'),('dash','none')]:
        st=obj(auto,'style:style',style_name=name,style_family='graphic')
        g={'draw_fill':'none' if fill=='none' else 'solid','draw_stroke':'none' if name=='label' else 'solid','svg_stroke_color':'#486071','svg_stroke_width':'0.031cm','draw_textarea_vertical_align':'middle','fo_padding':'0.06cm'}
        if fill!='none':g['draw_fill_color']=fill
        obj(st,'style:graphic-properties',**g)
    for name,size,align,bold in [('body','19.2pt','center','normal'),('bold','19.2pt','center','bold'),('title','23pt','left','bold'),('edgeText','15.5pt','center','bold')]:
        st=obj(auto,'style:style',style_name=name,style_family='paragraph')
        obj(st,'style:paragraph-properties',fo_text_align=align,fo_margin='0cm',fo_line_height='102%')
        obj(st,'style:text-properties',fo_font_size=size,style_font_size_asian=size,fo_font_family='PingFang SC',style_font_family_asian='PingFang SC',fo_font_weight=bold,style_font_weight_asian=bold,fo_color='#1E3142')
    vertices={c.get('id'):c for c in cells if c.get('vertex')}
    def rect(cell):
        g=cell.find('mxGeometry')
        return [float(g.get(k)) for k in ('x','y','width','height')]
    def points(cell,style,location):
        a=vertices[cell.get(location)]; gx,gy,w,h=rect(a)
        prefix='exit' if location=='source' else 'entry'
        return gx+w*float(style[prefix+'X']),gy+h*float(style[prefix+'Y'])
    def line(points,arrow=False,dash=False):
        for i,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
            if dash and i<len(points)-2:
                from math import hypot
                L=hypot(u-x,v-y)
                if L:
                    for start in range(0,int(L),12):
                        t,b=start/L,min((start+7)/L,1)
                        obj(page,'draw:line',draw_style_name='edge',svg_x1=cm(x+(u-x)*t),svg_y1=cm(y+(v-y)*t),svg_x2=cm(x+(u-x)*b),svg_y2=cm(y+(v-y)*b))
            else:
                obj(page,'draw:line',draw_style_name='edge',svg_x1=cm(x),svg_y1=cm(y),svg_x2=cm(u),svg_y2=cm(v))
        if arrow:
            from math import hypot
            (x,y),(u,v)=points[-2:]
            L=hypot(u-x,v-y) or 1
            ux,uy=(u-x)/L,(v-y)/L
            poly([(u,v),(u-9*ux+4*uy,v-9*uy-4*ux),(u-9*ux-4*uy,v-9*uy+4*ux)],'arrowFill')
    st=obj(auto,'style:style',style_name='arrowFill',style_family='graphic')
    obj(st,'style:graphic-properties',draw_fill='solid',draw_fill_color='#486071',draw_stroke='none')
    def poly(points,style):
        minx=min(p[0] for p in points); miny=min(p[1] for p in points)
        w=max(p[0] for p in points)-minx; h=max(p[1] for p in points)-miny
        obj(page,'draw:polygon',draw_style_name=style,svg_x=cm(minx),svg_y=cm(miny),svg_width=cm(w),svg_height=cm(h),
            svg_viewBox=f'0 0 {max(round(w*10),1)} {max(round(h*10),1)}',draw_points=' '.join(f'{round((x-minx)*10)},{round((y-miny)*10)}' for x,y in points))
    def txt(x,y,w,h,labels,title='body'):
        frame=obj(page,'draw:frame',draw_style_name='label',svg_x=cm(x),svg_y=cm(y),svg_width=cm(w),svg_height=cm(h))
        box=obj(frame,'draw:text-box')
        for i,label in enumerate(labels):
            obj(box,'text:p',text_style_name=('bold' if i==0 and len(labels)>1 else title)).text=label
    edge_labels=[]
    for c in cells:
        if c.get('edge')!='1': continue
        style=dict(t.split('=',1) for t in c.get('style').split(';') if '=' in t)
        a,b=points(c,style,'source'),points(c,style,'target')
        mid=[(float(p.get('x')),float(p.get('y'))) for p in c.findall('./mxGeometry/Array/mxPoint')]
        path_points=[a,*mid,b]
        if len(path_points)==2 and abs(a[0]-b[0])>2 and abs(a[1]-b[1])>2:
            path_points=[a,(a[0],(a[1]+b[1])/2),(b[0],(a[1]+b[1])/2),b]
        line(path_points,True,style.get('dashed')=='1')
        label=c.get('value')
        if label:
            pairs=list(zip(path_points,path_points[1:]))
            p1,p2=max(pairs,key=lambda p:abs(p[0][0]-p[1][0])+abs(p[0][1]-p[1][1]))
            cx=(p1[0]+p2[0])/2;cy=(p1[1]+p2[1])/2
            if abs(p1[0]-p2[0])>abs(p1[1]-p2[1]):cy-=15
            else:cx+=25 if len(label)<=1 else 54
            edge_labels.append((cx,cy,label))
    for c in vertices.values():
        x,y,w,h=rect(c); shape=c.get('style')
        labels=[unescape(re.sub('<[^>]+>','',l)) for l in c.get('value').split('<br>')]
        if c.get('id') in {'header','caption'}:
            txt(x,y,w,h,labels,'title' if c.get('id')=='header' else 'body')
            continue
        style='decision' if 'F8EFE5' in shape else 'end' if 'DFEAF1' in shape else 'normal'
        if 'rhombus' in shape:
            poly([(x+w/2,y),(x+w,y+h/2),(x+w/2,y+h),(x,y+h/2)],style)
        elif 'parallelogram' in shape:
            poly([(x+20,y),(x+w,y),(x+w-20,y+h),(x,y+h)],style)
        else:
            options={'draw_corner_radius':'0.38cm'} if style=='end' else {}
            obj(page,'draw:rect',draw_style_name=style,svg_x=cm(x),svg_y=cm(y),svg_width=cm(w),svg_height=cm(h),**options)
        txt(x+6,y+4,w-12,h-8,labels)
    for x,y,label in edge_labels:
        txt(x-58,y-14,116,28,[label],'edgeText')
    ET.ElementTree(root).write(folder/f'{path.stem}.fodg',encoding='utf-8',xml_declaration=True)

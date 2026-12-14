"""DXF engineering sections/dimensions from the same V4 B-rep section and CAD parameters."""
from pathlib import Path
import sys,json,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import ezdxf,cadquery as cq
from ezdxf.addons.drawing import RenderContext,Frontend,svg,layout,config
from ezdxf.enums import TextEntityAlignment
O=R/'figures';CAD=R.parent/'final40/cad';P=json.loads((CAD/'parameters.json').read_text())
def new():
 d=ezdxf.new('R2013',setup=True);d.units=4
 for name,color,lw,lt in [('OUTLINE',7,50,'CONTINUOUS'),('HATCH',8,18,'CONTINUOUS'),('DIM',7,25,'CONTINUOUS'),('CENTER',4,18,'CENTER'),('CONSTRUCTION',8,18,'DASHED')]:d.layers.new(name,dxfattribs={'color':color,'lineweight':lw,'linetype':lt})
 d.styles.new('CN',dxfattribs={'font':'PingFang.ttc'});return d,d.modelspace()
def text(m,s,x,y,h=2.3,layer='DIM'):
 return m.add_text(s,dxfattribs={'height':h,'layer':layer,'style':'CN'}).set_placement((x,y),align=TextEntityAlignment.MIDDLE_CENTER)
def dim(m,p1,p2,base,angle=0,caption='<>'):
 v=m.add_linear_dim(base=base,p1=p1,p2=p2,angle=angle,text=caption,override={'dimtxt':2.2,'dimasz':1.5,'dimgap':.7,'dimexo':.8,'dimexe':1.3,'dimclrd':7,'dimclre':7,'dimclrt':7,'dimdec':3,'dimtad':1,'dimtix':0,'dimtofl':1,'dimtih':1,'dimtoh':1},dxfattribs={'layer':'DIM'});
 if caption in ['2.522','5.000']:v.set_location((base[0]+6,(p1[1]+p2[1])/2),leader=True,relative=False)
 v.render()
def export(d,name):
 d.saveas(O/(name+'.dxf'));backend=svg.SVGBackend();ctx=RenderContext(d)
 cfg=config.Configuration(background_policy=config.BackgroundPolicy.WHITE,color_policy=config.ColorPolicy.BLACK,lineweight_policy=config.LineweightPolicy.ABSOLUTE)
 Frontend(ctx,backend,config=cfg).draw_layout(d.modelspace(),finalize=True)
 page=layout.Page(0,0,margins=layout.Margins.all(3),max_width=200)
 (O/(name+'.svg')).write_text(backend.get_string(page,settings=layout.Settings(output_layers=True,max_stroke_width=.6,min_stroke_width=.12)))
d,m=new();section=json.loads((R.parent/'final40/section.json').read_text())
# Coordinates below are unscaled mm, translated only. Closed section contours remain actual CAD geometry.
ox,oy=35,5
for name,faces in section.items():
 for wires in faces:
  if not wires:continue
  for w in wires:
   pts=[(a+ox,b+oy) for a,b in w];m.add_lwpolyline(pts,close=True,dxfattribs={'layer':'OUTLINE'})
  if not name.startswith(('57','58','59','60')):
   hatch=m.add_hatch(color=8,dxfattribs={'layer':'HATCH'});hatch.set_pattern_fill('ANSI31',scale=.5,angle=0 if name.startswith('53') else 90)
   for i,w in enumerate(wires):hatch.paths.add_polyline_path([(a+ox,b+oy) for a,b in w],is_closed=True,flags=1 if i==0 else 0)
m.add_line((ox,oy+7),(ox,oy+38),dxfattribs={'layer':'CENTER'})
# Contact reference A at z=12; projection is not a fitted sensor specification.
m.add_line((ox-28,oy+12),(ox+28,oy+12),dxfattribs={'layer':'CONSTRUCTION'})
text(m,'A',ox+30,oy+12,2.2)
dim(m,(ox-9,oy+33),(ox+9,oy+33),(ox,oy+39),caption='%%c18')
front=12-P['probe_protrusion_mm'];dim(m,(ox+5.9,oy+front),(ox+20,oy+12),(ox+34,oy),90,caption='2.522')
dim(m,(ox+2.25,oy+26),(ox+2.25,oy+31),(ox+25,oy),90,caption='5.000')
text(m,'A—A 轴向剖视',ox,oy+47,3)
text(m,'单位：mm；尺寸为名义研究值',ox,oy+43.5,2.2)
# Leaders use explicit correspondence to physical features.
for x,z,tx,tz,s in [(-8,25,4,35,'壳体'),(0,11,4,8,'探头包络'),(2.2,25.5,9,25,'止挡环')]:
 m.add_lwpolyline([(ox+x,oy+z),(tx,tz),(tx-3,tz)],dxfattribs={'layer':'DIM'});text(m,s,tx-2,tz+1.8,2)
# Radial envelope detail B, deliberately separated from the axial section.
sx,sy=105,29;scale=18;wire=P['probe_wire_mm'];gap=P['probe_stop_radial_gap_mm']
# Stop outer surface is x=0; the nearest wire surface is x=gap in enlarged coordinates.
m.add_lwpolyline([(sx-5,sy-10),(sx,sy-10),(sx,sy+10),(sx-5,sy+10)],dxfattribs={'layer':'OUTLINE'})
m.add_circle((sx+scale*(gap+wire/2),sy),scale*wire/2,dxfattribs={'layer':'OUTLINE'})
v=m.add_linear_dim(base=(sx,sy-15),p1=(sx,sy),p2=(sx+scale*gap,sy),angle=0,text='0.220',override={'dimtxt':2.2,'dimasz':1.1,'dimgap':.7,'dimexo':1,'dimexe':1.1,'dimdec':3},dxfattribs={'layer':'DIM'});v.render()
text(m,'B  径向包络放大示意',sx+4,sy+17,2.7)
text(m,'止挡外圆',sx-4,sy+12,2.1);text(m,'弹簧线材',sx+12,sy+9,2.1)
text(m,'D = 5.400；d = 0.460',sx+5,sy-21,2.2)
text(m,'(D − d)/2 − R = 0.220',sx+5,sy-25,2.2)
text(m,'B为径向包络，不表示螺旋线材与止挡同高相交。',69,-2,2.2)
export(d,'section')
# A separate plan view gives contact coordinates and real geometric references.
d,m=new();ox,oy=42,42
foot=cq.importers.importStep(str(CAD/'parts/50_three_point_footplate.step')).val();bb=foot.BoundingBox();radius=bb.xlen/2
m.add_circle((ox,oy),radius,dxfattribs={'layer':'OUTLINE'});m.add_circle((ox,oy),10,dxfattribs={'layer':'OUTLINE'})
m.add_circle((ox,oy),5.9,dxfattribs={'layer':'OUTLINE'});m.add_circle((ox,oy),4.8,dxfattribs={'layer':'OUTLINE'})
m.add_line((ox-30,oy),(ox+30,oy),dxfattribs={'layer':'CENTER'});m.add_line((ox,oy-30),(ox,oy+30),dxfattribs={'layer':'CENTER'})
points=[];audit=[]
for i in range(3):
 sh=cq.importers.importStep(str(CAD/'parts'/f'51_pad_{i}.step')).val();c=sh.Center();b=sh.BoundingBox();x,y=c.x,c.y;rad=b.xlen/2;points.append((ox+x,oy+y));m.add_circle((ox+x,oy+y),rad,dxfattribs={'layer':'OUTLINE'});text(m,f'P{i+1}',ox+x,oy+y+6,2.5)
 audit.append({'pad':i+1,'center_x_mm':x,'center_y_mm':0.0 if abs(y)<1e-9 else y,'radius_mm':rad})
m.add_lwpolyline(points,close=True,dxfattribs={'layer':'CONSTRUCTION'})
m.add_circle((ox,oy),20,dxfattribs={'layer':'CENTER'})
dim(m,(ox-25,oy),(ox+25,oy),(ox,oy-35),caption='%%c50')
dim(m,(ox,oy),(ox+20,oy),(ox,oy+34),caption='20.000')
text(m,'接触面平面图（从壁面侧观察）',ox,oy+43,3)
text(m,'虚线为支撑三角形与分布圆',ox,oy+38,2.2)
for xcut in [ox-28,ox+28]:
 m.add_line((xcut,oy-3),(xcut,oy+3),dxfattribs={'layer':'DIM'})
 m.add_solid([(xcut,oy+3),(xcut-1,oy+1),(xcut+1,oy+1)],dxfattribs={'layer':'DIM'})
 text(m,'A',xcut,oy-5,2.3)
m.add_lwpolyline([(ox-3,oy),(ox-20,oy-9),(ox-26,oy-9)],dxfattribs={'layer':'DIM'});text(m,'中心探头',ox-27,oy-12,2.1)
text(m,'接触点坐标 / mm',104,72,2.8)
for j,a in enumerate(audit):text(m,f"P{j+1}  ({a['center_x_mm']:.3f}, {a['center_y_mm']:.3f})",104,63-8*j,2.4)
text(m,'足垫直径 7.000',104,32,2.4);text(m,'分布圆半径 20.000',104,24,2.4)
text(m,'探头名义突出量 2.522',104,16,2.4)
text(m,'几何同源：V4 STEP；不含制造公差或材料验收结论。',72,-2,2.2)
export(d,'contact_plan')
(R/'cad_drawing_audit.json').write_text(json.dumps({'source':'work/final40/cad','contact_points_from_STEP':audit,'section_source':'work/final40/section.json','nominal_dimensions_only':True,'spring_radial_gap_mm':gap},ensure_ascii=False,indent=2))
print('Native dimensioned DXF section and CAD-derived contact plan exported')

from pathlib import Path
import sys,json,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));import cadquery as cq
from lxml import etree as E
SVG='http://www.w3.org/2000/svg';O=R/'figures';P=json.loads((R/'cad/parameters.json').read_text())
def svg(w=1200,h=900):return E.Element('{'+SVG+'}svg',nsmap={None:SVG},width=str(w),height=str(h),viewBox=f'0 0 {w} {h}')
def el(root,tag,**kw):return E.SubElement(root,'{'+SVG+'}'+tag,**{k.replace('_','-'):str(v) for k,v in kw.items()})
def txt(root,x,y,s,size=26,color='#26333e'):t=el(root,'text',x=x,y=y,font_size=size,font_family='Heiti SC, sans-serif',fill=color);t.text=s
def line(root,x1,y1,x2,y2,c='#41515d',width=2):el(root,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=c,stroke_width=width)
def box(root,x,y,w,h,label,fill='#e9f0f3'):
 el(root,'rect',x=x,y=y,width=w,height=h,rx=3,fill=fill,stroke='#526977',stroke_width=2);txt(root,x+15,y+42,label,24)
root=svg();txt(root,35,55,'四接触载荷预算：检测与支撑共同使用总反力',32)
box(root,380,115,430,100,'机械端总反力 N');line(root,595,215,595,300)
box(root,110,330,450,110,'三点支撑：N − Q','#e3efe9');box(root,710,330,350,110,'中心探头：Q','#e7edf4');line(root,595,300,335,330);line(root,595,300,885,330)
txt(root,110,515,'足端摩擦容量：μf (N − Q)',26);txt(root,710,515,'探头摩擦容量：μq Q',26)
txt(root,110,600,'总容量 C = μf N − (μf − μq) Q',31);txt(root,110,670,'当 μq < μf 时，探头分流会减少可用切向摩擦。',26)
txt(root,110,755,'同时检查：探头力窗口、各足正载荷、倾转误差和机构限位。',24)
txt(root,110,815,'原创推演示意；参数假设须通过独立测力与摩擦标定替换。',22,'#667680');(O/'09_load_path.svg').write_bytes(E.tostring(root))
root=svg();txt(root,35,55,'七自由度机械子系统与功率一致的接触映射',32)
box(root,50,130,250,90,'平台法向 zb');box(root,450,130,280,90,'末端法向 z');box(root,900,130,240,90,'探头法向 zp');line(root,300,175,450,175);line(root,730,175,900,175)
txt(root,305,125,'kn、cn、预紧',22);txt(root,750,125,'线性或近恒力芯',22)
box(root,260,330,300,100,'双切向 ux、uy');box(root,690,330,330,100,'双倾转 ψx、ψy');line(root,590,220,590,300);line(root,590,300,410,330);line(root,590,300,855,330)
txt(root,70,530,'足端法向间隙：δi = z + ri · ψ − gi',28);txt(root,70,600,'切向接触速度：vt = u̇ + h ψ̇',28)
txt(root,70,670,'广义载荷由同一个接触映射回传，摩擦功率非正。',25)
txt(root,70,745,'壁面单边接触 / 正则化摩擦 / 伸缩止挡 / 探头独立运动',24)
txt(root,70,815,'仅为机械子系统；不含旋翼、完整飞控和检测信号传播。',22,'#667680');(O/'13_dof_model.svg').write_bytes(E.tostring(root))
# Exact CAD half-section projection: retain y>=0 and view toward its cut face.
parts=[]
for row in json.loads((R/'cad/bom.json').read_text()):
 if row['name'][:2] in ['53','54','55','56','57','58','59']:
  sh=cq.importers.importStep(str(R/'cad/parts'/(row['name']+'.step'))).val();cut=sh.intersect(cq.Workplane('XY').box(60,30,80).translate((0,15,20)).val())
  if cut.Volume()>1e-5:parts.append(cut)
section=cq.Compound.makeCompound(parts);raw=cq.exporters.getSVG(section,opts={'projectionDir':(0,-1,0),'width':640,'height':760,'marginLeft':40,'marginTop':30,'showAxes':False,'showHidden':False,'strokeWidth':.25})
root=svg();txt(root,35,50,'可更换线性探头芯：CAD半剖投影与尺寸核对',32);sub=E.fromstring(raw.encode());sub.set('x','20');sub.set('y','90');root.append(sub)
labels=[('目标刚度',f"{P['probe_stiffness_target_N_m']:.0f} N/m"),('未加载突出量',f"{P['probe_protrusion_mm']:.3f} mm"),('增量回缩限位','5.0 mm'),('本体外径','18 mm'),('壳体内孔','12.6 mm'),('导向杆直径','4.0 mm'),('弹簧中径 / 线径',f"5.0 / {P['probe_wire_mm']:.3f} mm"),('运动件','活塞、导向杆、检测头包络')]
for i,(a,b) in enumerate(labels):txt(root,700,150+i*65,a,22,'#637780');txt(root,700,178+i*65,b,24)
txt(root,650,750,'壳体与运动件均来自分件STEP。',22);txt(root,650,790,'传感器型号、配合公差和弹簧端部待定。',20);txt(root,650,830,'此图用于方案核对，不作为加工批准图。',20);(O/'21_probe_section.svg').write_bytes(E.tostring(root))
print('Three engineering SVGs created from model and definitions')

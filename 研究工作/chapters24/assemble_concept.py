"""Illustrative CAD topology for the three independent compliant branches in §2.2.1."""
from pathlib import Path
import math,json
import cadquery as cq
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt

W=Path(__file__).resolve().parent
prior=(W.parent/'v2_engineering/drawings.py').read_text().split('\nfront = from_cad',1)[0]
exec(compile(prior,__file__,'exec'))
A=[]
V=cq.Vector
def ring(outer,inner,z,height):
    return cq.Workplane('XY').workplane(offset=z).circle(outer).circle(inner).extrude(height).val()
def cyl(r,z,h,x=0,y=0):
    return cq.Solid.makeCylinder(r,h,V(x,y,z))
def tube(a,b,r):
    a,b=V(*a),V(*b)
    return cq.Solid.makeCylinder(r,(b-a).Length,a,(b-a).normalized())
def box(x,y,z,a,b,c):
    return cq.Workplane('XY').box(a,b,c).translate((x,y,z)).val()
def add(name,*shapes):
    for i,s in enumerate(shapes):
        assert s.isValid(),name
        A.append((f'{name}_{i}',s))

# Nominal illustrative geometry only. The document supplies architecture, not fabrication dimensions.
upper=ring(45,22,86,4)
for a in (0,90,180,270):
    x,y=35*math.cos(math.radians(a)),35*math.sin(math.radians(a))
    upper=upper.cut(cyl(2.5,85,6,x,y))
add('mounting_flange',upper)
add('upper_yoke',box(-32,0,74,7,15,24),box(32,0,74,7,15,24))
outer=ring(32,26,61,7)
add('gimbal_outer',outer,tube((-37,0,64.5),(-28,0,64.5),3),tube((28,0,64.5),(37,0,64.5),3))
inner=ring(24,18,56,6)
add('gimbal_inner',inner,tube((0,-31,60),(0,-21,60),2.8),tube((0,21,60),(0,31,60),2.8))
carrier=ring(43,15,48,4)
add('contact_carrier',carrier,tube((0,-20,51),(0,-20,59),2),tube((0,20,51),(0,20,59),2))
add('center_probe',ring(10,6,17,31),cyl(7,0,22),cyl(8.5,-2,4))
for i,degrees in enumerate((90,210,330),1):
    x,y=33*math.cos(math.radians(degrees)),33*math.sin(math.radians(degrees))
    branch=ring(9,6,24,23).translate((x,y,0))
    key=f'independent_foot_{i}'
    add(key,branch,cyl(4.8,8,25,x,y),cyl(7.3,3,6,x,y),cyl(10,0,4,x,y),cyl(10.5,43,5,x,y))
    tangent=(-math.sin(math.radians(degrees)),math.cos(math.radians(degrees)))
    xx,yy=x+10*tangent[0],y+10*tangent[1]
    add(f'parallel_damper_{i}',cyl(3.2,24,23,xx,yy),cyl(1.6,10,17,xx,yy),
        tube((x,y,10),(xx,yy,10),1.9))
    add(f'low_stroke_adjuster_{i}',cyl(4.8,29,18,x-9*tangent[0],y-9*tangent[1]))
stock=cq.Compound.makeCompound([s for n,s in A])
camera=(-1,-1,-.57)
basis=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
a=-math.pi/2-math.atan2(-basis.YDirection().Z(),basis.XDirection().Z())
c,s=math.cos(a),math.sin(a)
paths=[[(c*x-s*y,s*x+c*y) for x,y in seq] for seq,_ in from_cad(project(stock,camera))]
(W/'new_topology_projection.json').write_text(json.dumps(paths))
ass=cq.Assembly(name='Three_independent_feet_concept')
for name,shape in A:
    ass.add(shape,name=name)
ass.save(str(W/'art'/'2-2_三独立支足概念组件.step'))
print(len(A),'个概念零件，完成轴测投影')

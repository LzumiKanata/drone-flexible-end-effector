from pathlib import Path
import json,math
import cadquery as cq
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
W=Path(__file__).resolve().parent
exec(compile((W.parent/'v2_engineering/drawings.py').read_text().split("\nfront = from_cad",1)[0],__file__,'exec'))
V=cq.Vector
def axes(model,camera):
    d=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
    angle=-math.pi/2-math.atan2(-d.YDirection().Z(),d.XDirection().Z())
    c,s=math.cos(angle),math.sin(angle)
    return [[(c*x-s*y,s*x+c*y) for x,y in pts] for pts,_ in from_cad(project(model,camera))]
def save(name,model,cam):
    result=axes(model,cam)
    (W/f'{name}.json').write_text(json.dumps(result))
    print(name,flush=True)
def block(x,y,z,w,d,h,fillet=0):
    s=cq.Workplane('XY').box(w,d,h)
    if fillet:s=s.edges('|Z').fillet(fillet)
    return s.translate((x,y,z)).val()
def rod(a,b,r):
    p,q=V(*a),V(*b)
    return cq.Solid.makeCylinder(r,(q-p).Length,p,(q-p).normalized())
feed=[block(0,0,0,250,102,9,4)]
for y in (-34,34):
    feed += [block(0,y,8,224,13,7)]
    for x in (-22,27):
        feed += [block(x,y,16,30,22,10,2)]
    for x in (-103,-70,-37,62,96):
        feed += [rod((x,y,12),(x,y,14),2.2)]
feed += [block(-88,0,23,17,53,33,3),block(89,0,22,14,48,28,2),
         rod((-81,0,22),(86,0,22),4.4),rod((-111,0,22),(-88,0,22),9),
         rod((-142,0,22),(-110,0,22),17),block(-130,0,20,14,37,35,3),
         block(3,0,28,106,86,8,6), block(39,0,48,14,67,34,3)]
for y in (-27,27):
    for x in (-32,18):
        feed+=[rod((x,y,32),(x,y,35),3)]
feed += [rod((48,0,51),(62,0,51),13)]
save('feed_iso',cq.Compound.makeCompound(feed),(-1,-.8,1.05))
save('feed_side',cq.Compound.makeCompound(feed),(0,-1,0))
names=['10_0_spring_guide','12_0_upper_spring_seat','13_0_normal_coil','11_0_lower_spring_seat']
entities=[]
for key,dz in zip(names,(46,18,0,-13)):
    solid=cq.importers.importStep(str(CAD/'parts'/f'{key}.step')).val()
    entities.append(solid.translate((0,-27,dz)))
save('normal_explode',cq.Compound.makeCompound(entities),(1,-.75,.31))
cq.exporters.export(cq.Compound.makeCompound(feed),str(W/'拟建双导轨进给台.step'))

from pathlib import Path
import math
import sys
import cadquery as cq

work=Path(__file__).resolve().parent
# Reuse the existing projection and sheet-layout functions without rebuilding earlier diagrams.
template=(work.parent/'v2_engineering/drawings.py').read_text().split("\nfront = from_cad",1)[0]
exec(compile(template.replace(".28/scale",".66/scale"),__file__,'exec'))

def box(x,y,z,dx,dy,dz):
    return cq.Workplane('XY').box(dx,dy,dz).translate((x,y,z)).val()

def cyl(x,y,z,r,h):
    return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z))

# Conceptual quadrotor envelope and adapter geometry, sized solely to show the integration.
platform=[box(0,0,9,164,84,16),box(0,0,18,94,74,8),box(-126,0,0,115,44,9),
          box(-183,0,0,7,71,70)]
for sx,sy in [(1,1),(-1,1),(-1,-1),(1,-1)]:
    x=sx*137
    y=sy*133
    angle=math.degrees(math.atan2(y,x))
    arm=box(0,0,0,math.hypot(x,y)*.68,12,9).rotate((0,0,0),(0,0,1),angle)
    platform.extend([arm.translate((.66*x,.66*y,5)),
                     cyl(x,y,5,14,17), cyl(x,y,22,6,5),
                     box(0,0,0,105,7,2).rotate((0,0,0),(0,0,1),angle+36).translate((x,y,24))])
parts=[cq.importers.importStep(str(p)).val().rotate((0,0,0),(0,1,0),90).translate((-289,0,0))
       for p in sorted((CAD/'parts').glob('*.step')) if 'coil' not in p.name]
mount=cq.Compound.makeCompound(platform+parts)
side=from_cad(project(mount,(0,-1,0)))
side=[([(-y,x) for x,y in points],mode) for points,mode in side]
views=[side,from_cad(project(mount,(-1,-1,1)))]
cq.exporters.export(mount,str(WORK/'无人机与探头概念总装.step'))
output(1,views,[1,1],24)
print('整机两幅视图已从CAD投影',flush=True)

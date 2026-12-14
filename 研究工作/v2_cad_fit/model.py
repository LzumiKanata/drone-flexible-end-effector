from pathlib import Path
import math,json
import cadquery as cq

W=Path(__file__).resolve().parent
OLD=W.parent/'v2_engineering'
exec(compile((OLD/'drawings.py').read_text().split("\nfront = from_cad",1)[0].replace(".28/scale",".58/scale"),__file__,'exec'))
cad=ROOT/'work/final40/cad'
V=cq.Vector

def box(x,y,z,dx,dy,dz):
    return cq.Workplane('XY').box(dx,dy,dz).translate((x,y,z)).val()

def rounded_plate(z,width,length,height,radius):
    return cq.Workplane('XY').box(length,width,height).edges('|Z').fillet(radius).translate((0,0,z)).val()

def cylinder_between(start,end,radius):
    a,b=V(*start),V(*end)
    return cq.Solid.makeCylinder(radius,(b-a).Length,a,(b-a).normalized())

def placed(shape):
    return shape.rotate((0,0,0),(0,1,0),90).translate((-300,0,0))

def load(name):
    return cq.importers.importStep(str(cad/'parts'/f'{name}.step')).val()

adapter=load('02_payload_adapter')
face=adapter.BoundingBox().zmax
assert abs(face-101)<.00001
holes=[(14,0),(-14,0),(0,14),(0,-14)]
plate=cq.Workplane('XY').workplane(offset=face).circle(24).extrude(6)
plate=plate.cut(cq.Workplane('XY').workplane(offset=face-1).circle(9).extrude(8))
plate=plate.cut(cq.Workplane('XY').workplane(offset=face-1).pushPoints(holes).circle(1.7).extrude(8)).val()
contact_area=plate.intersect(adapter).Volume()
assert contact_area<1e-7 and adapter.distance(plate)<1e-7
for x,y in holes:
    bolt_test=cq.Solid.makeCylinder(1.68,14,V(x,y,93))
    assert adapter.intersect(bolt_test).Volume()+plate.intersect(bolt_test).Volume()<1e-8
guide_test=cq.Solid.makeCylinder(8.9,16,V(0,0,93))
assert adapter.intersect(guide_test).Volume()+plate.intersect(guide_test).Volume()<1e-8
probe=load('59_probe_sensor_envelope')
feet=[load(f'51_pad_{i}') for i in range(3)]
foot_plane=feet[0].BoundingBox().zmin
gap=foot_plane-probe.BoundingBox().zmin
params=json.loads((cad/'parameters.json').read_text())
assert abs(gap-params['probe_protrusion_mm'])<1e-8
assert all(abs(foot.Center().x**2+foot.Center().y**2-400)<1e-7 for foot in feet)
assert abs(placed(probe).BoundingBox().xmin+300-probe.BoundingBox().zmin)<1e-8

core=[
    ('下机架板',rounded_plate(-10,97,202,5,13)),('上机架板',rounded_plate(17,105,213,4,15)),
    ('电池盒',rounded_plate(3,63,113,18,9)),('机体舱盖',rounded_plate(25,69,135,13,13)),
    ('航电舱',box(-39,0,4,54,67,16)),('尾部防护',rounded_plate(2,82,181,3,13)),
    ('接口加强板',box(-104,0,-2,15,65,33)),('四孔转接法兰',placed(plate)),
]
for y in (-17,17):
    core.extend([('转接支杆',box(-152,y,-2,82,9,12)),
                 ('支杆腹撑',cylinder_between((-184,y,-6),(-113,y,-16),3.5))])
for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1)):
    x,y=sx*146,sy*139
    arm_start=(sx*43,sy*28,-3)
    arm_end=(x,y,-3)
    core.extend([
      ('碳管机臂外形',cylinder_between(arm_start,arm_end,8)),
      ('机臂根部夹座',box(sx*48,sy*31,-3,23,18,17)),
      ('电机底座',cq.Solid.makeCylinder(19,6,V(x,y,-4))),
      ('电机外壳',cq.Solid.makeCylinder(13,19,V(x,y,2))),
      ('电机顶盖',cq.Solid.makeCylinder(11,3,V(x,y,21))),
      ('桨毂',cq.Solid.makeCylinder(6,6,V(x,y,24)))
    ])
    rotation=math.degrees(math.atan2(y,x))+27
    blade=cq.Workplane('XY').polyline([(6,-2),(21,-7),(52,-8),(77,-4),(82,-1),(72,3),(35,6),(11,3)]).close().extrude(2).val()
    for turn in (rotation,rotation+180):
        core.append(('桨叶外形',blade.rotate((0,0,0),(0,0,1),turn).translate((x,y,26))))
for y in (-48,48):
    core.extend([
       ('起落架滑橇',cylinder_between((-86,y,-46),(83,y,-46),4)),
       ('前起落撑',cylinder_between((-48,y*.58,-11),(-65,y,-46),4)),
       ('后起落撑',cylinder_between((48,y*.58,-11),(64,y,-46),4)),
    ])
paths=sorted((cad/'parts').glob('*.step'))
all_parts=[(part.stem, cq.importers.importStep(str(part)).val()) for part in paths]
assert len(all_parts)==84
fixed_air=cq.Compound.makeCompound([part for _,part in core])
projection=cq.Compound.makeCompound([part for _,part in core]+[placed(part) for name,part in all_parts if 'coil' not in name])
# Check the new interface against the exact probe and contact face. This is not a flight-clearance check.
for name,sh in all_parts:
    if 'coil' not in name:
        assert placed(plate).intersect(placed(sh)).Volume()<1e-7,name
for name,sh in core:
    assert sh.isValid(),name
ass=cq.Assembly(name='UAV_integration_concept')
for idx,(name,sh) in enumerate(core):
    ass.add(sh,name=f'platform_{idx:02d}')
for name,sh in all_parts:
    ass.add(placed(sh),name=name)
ass.save(str(W/'无人机与V4探头概念总装.step'))
contact=cq.Compound.makeCompound([load('50_three_point_footplate'),probe,load('56_probe_plunger')]+feet)
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
camera=(-1,-1,1.1)
basis=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
ux=basis.XDirection().Z()
uy=-basis.YDirection().Z()
rotation=-math.pi/2-math.atan2(uy,ux)
cs,sn=math.cos(rotation),math.sin(rotation)
iso=[([(cs*x-sn*y,sn*x+cs*y) for x,y in points],mode)
     for points,mode in from_cad(project(projection,camera))]
end=from_cad(project(contact,(0,0,-1)))
output(1,[iso,end],[1,2.1],28)
(W/'CAD核对记录.json').write_text(json.dumps({
    'V4 entities in STEP':len(all_parts),
    'mounting datum z_mm':face,
    'V4 hole radius from axis_mm':14,
    'four holes diameter_mm':3.4,
    'central opening diameter_mm':18,
    'axial projection beyond the feet_mm':gap,
    'foot centers radius_mm':20,
    'flange-to-adapter nominal separation_mm':adapter.distance(plate),
    'platform':'schematic airframe geometry; actual selection pending',
    'projection_scope':'springs omitted from line art to reduce hidden-line clutter, retained in STEP'
},ensure_ascii=False,indent=2))
print('V4 84实体、法兰贴合、4孔、中心孔及探头突出量已核对',flush=True)

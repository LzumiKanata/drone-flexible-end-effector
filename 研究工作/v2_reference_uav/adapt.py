from pathlib import Path
import math,json,hashlib
import cadquery as cq
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
W=Path(__file__).resolve().parent
exec(compile((W.parent/'v2_engineering/drawings.py').read_text().split("\nfront = from_cad",1)[0].replace(".28/scale",".51/scale"),__file__,'exec'))
P=ROOT/'work/final40/cad/parts'
V=cq.Vector
source=W/'Holybro_X500v2官方机架.step'
origin=cq.importers.importStep(str(source)).val()
airframe=origin.rotate((0,0,0),(1,0,0),90)
stock=airframe.Solids()
assert len(stock)==244
bounds={id(s):s.BoundingBox() for s in stock}
def dims(s):
    b=bounds[id(s)]
    return b.xlen,b.ylen,b.zlen
rails=[s for s in stock if 249<dims(s)[0]<251 and 9<dims(s)[1]<10 and 9<dims(s)[2]<10]
assert len(rails)==2
rail_y=sorted(round(bounds[id(s)].center.y,3) for s in rails)
rail_z=round(rails[0].BoundingBox().center.z,3)
assert rail_y==[-30,30] and rail_z==-13
motor_solids=[s for s in stock if 28<dims(s)[0]<29 and 28<dims(s)[1]<29 and 51<dims(s)[2]<52]
assert len(motor_solids)==8
rotor_xy=176.876
rotor_z=max(bounds[id(s)].zmax for s in motor_solids)
radius=127.0
projections=[]
prop_shapes=[]
for i,(dx,dy) in enumerate(((1,1),(1,-1),(-1,-1),(-1,1))):
    x,y=dx*rotor_xy,dy*rotor_xy
    # 1045 planform is a drawing proxy. Sweep bounds use the nominal 10-in diameter.
    blade=cq.Workplane('XY').polyline([(6,-3),(24,-9),(76,-13),(113,-8),(127,-2),(122,3),(78,10),(24,8)]).close().extrude(1.4).val()
    for offset in (0,180):
        prop_shapes.append(blade.rotate((0,0,0),(0,0,1),(22+31*i+offset)).translate((x,y,rotor_z+1)))
    prop_shapes.append(cq.Solid.makeCylinder(8,4,V(x,y,rotor_z)))
target_z=-70
translation=-392
def probe_transform(s):
    return s.rotate((0,0,0),(0,1,0),90).translate((translation,0,target_z))
def load(p):
    return cq.importers.importStep(str(p)).val()
all_parts=[(p.stem,load(p)) for p in sorted(P.glob('*.step'))]
assert len(all_parts)==84
parts=dict(all_parts)
mount=parts['02_payload_adapter']
face=mount.BoundingBox().zmax
flange=cq.Workplane('XY').workplane(offset=face).circle(24).extrude(6)
flange=flange.cut(cq.Workplane('XY').workplane(offset=face-1).circle(9).extrude(8))
holes=[(14,0),(-14,0),(0,14),(0,-14)]
flange=flange.cut(cq.Workplane('XY').workplane(offset=face-1).pushPoints(holes).circle(1.7).extrude(8)).val()
assert mount.distance(flange)<1e-7 and mount.intersect(flange).Volume()<1e-8
for x,y in holes:
    gauge=cq.Solid.makeCylinder(1.68,14,V(x,y,93))
    assert mount.intersect(gauge).Volume()+flange.intersect(gauge).Volume()<1e-8
flange=probe_transform(flange)
def radial_bar(a,b,r):
    a,b=V(*a),V(*b)
    return cq.Solid.makeCylinder(r,(b-a).Length,a,(b-a).normalized())
def box(x,y,z,w,d,h):
    return cq.Workplane('XY').box(w,d,h).translate((x,y,z)).val()

def overlapping_bounds(l,h):
    return all(getattr(l,d+'max')>getattr(h,d+'min')+1e-6 and
               getattr(h,d+'max')>getattr(l,d+'min')+1e-6 for d in 'xyz')

designs=[]
for rail_x in (-77.0,-68.0,-60.0):
    pieces=[('V4_flange',flange)]
    join_x=translation+face+6
    for i,y in enumerate(rail_y,1):
        sleeve=cq.Solid.makeCylinder(8.5,15,V(rail_x-7.5,y,rail_z),V(1,0,0))
        core=cq.Solid.makeCylinder(4.7,17,V(rail_x-8.5,y,rail_z),V(1,0,0))
        pieces.append((f'rail_clamp_{i}',sleeve.cut(core)))
        pieces.append((f'drop_link_{i}',radial_bar((rail_x,y,rail_z-7.8),(rail_x,y,target_z),4.2)))
        # Lower bridge passes forward below the original camera-mount plane.
        pieces.append((f'boom_{i}',radial_bar((rail_x,y,target_z),(join_x,y/2,target_z),4.8)))
    pieces.append(('cross_brace',box(rail_x-25,0,target_z,7,60,5)))
    overlaps=[]
    for label,shape in pieces:
        b=shape.BoundingBox()
        for j,s in enumerate(stock):
            if not overlapping_bounds(b,bounds[id(s)]):
                continue
            v=shape.intersect(s).Volume()
            if v>1e-4:
                overlaps.append((label,j,v))
    designs.append((rail_x,overlaps))
    if not overlaps:
        break
assert not overlaps,designs
probe=probe_transform(parts['59_probe_sensor_envelope'])
feet=[probe_transform(parts[f'51_pad_{i}']) for i in range(3)]
ahead=feet[0].BoundingBox().xmin-probe.BoundingBox().xmin
assert abs(ahead-2.52199860185707)<1e-8
probe_min=probe.BoundingBox().xmin
rotor_edge=-rotor_xy-radius
assert rotor_edge-probe_min>0
for name,s in all_parts:
    sh=probe_transform(s)
    b=sh.BoundingBox()
    for obj in stock:
        if overlapping_bounds(b,bounds[id(obj)]):
            assert sh.intersect(obj).Volume()<1e-5,name
print('导轨位置',rail_y,rail_z,'装配位',rail_x,'机架与转接件无名义实体交叠',flush=True)
ass=cq.Assembly(name='Holybro_X500_V2_V4_reference_fit')
ass.add(airframe,name='Holybro_X500_V2_manufacturer_geometry')
for name,s in pieces:
    ass.add(s,name=name)
for name,s in all_parts:
    ass.add(probe_transform(s),name=name)
# The supplier model does not contain blades. Illustrative blade outlines stay in the figure only.
ass.save(str(W/'X500V2与V4装机参考.step'))
stock_fig=[s for s in stock if max(dims(s))>=11.5]
shape=cq.Compound.makeCompound(stock_fig+prop_shapes+[s for _,s in pieces]+[
    probe_transform(s) for name,s in all_parts if 'coil' not in name])
camera=(-1,-.82,.64)
basis=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
turn=-math.pi/2-math.atan2(-basis.YDirection().Z(),basis.XDirection().Z())
cs,sn=math.cos(turn),math.sin(turn)
iso=[([(cs*x-sn*y,sn*x+cs*y) for x,y in points],mode)
     for points,mode in from_cad(project(shape,camera))]
contact=from_cad(project(cq.Compound.makeCompound([parts['50_three_point_footplate'],
         parts['59_probe_sensor_envelope'],parts['56_probe_plunger']]+[parts[f'51_pad_{i}'] for i in range(3)]),(0,0,-1)))
output(1,[iso,contact],[1,1.85],24)
record={'official_file_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'source_solids':len(stock),
        'probe_solids':len(all_parts),'rail_center_offsets_mm':rail_y,'rail_elevation_mm':rail_z,
        'mount_on_rail_x_mm':rail_x,'rotor_diameter_for_illustration_mm':254,
        'level_axis_nominal_rotor_to_probe_plane_mm':round(rotor_edge-probe_min,2),
        'probe_protrusion_mm':ahead,'vehicle_parts_retained_in_STEP':len(stock),
        'drawing_note':'Official fuselage, propulsion mounts and motors; rotor illustration approximates the 1045 blade planform.'}
(W/'装配几何核对.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
print(record,flush=True)

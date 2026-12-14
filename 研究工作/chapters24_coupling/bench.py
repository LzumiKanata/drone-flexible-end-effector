from pathlib import Path
import json,math
import cadquery as cq
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
W=Path(__file__).resolve().parent
exec(compile((W.parent/'v2_engineering/drawings.py').read_text().split("\nfront = from_cad",1)[0],__file__,'exec'))
V=cq.Vector
D=CAD/'parts'
A=[]
def block(x,y,z,w,d,h):
    return cq.Workplane('XY').box(w,d,h).translate((x,y,z)).val()
def shaft(x,y,z,length,radius):
    return cq.Solid.makeCylinder(radius,length,V(x,y,z),V(1,0,0))
def vertical_flange(x,length,r,bore,holes=(),holes_r=0):
    s=shaft(x,0,104,length,r)
    if bore:s=s.cut(shaft(x-1,0,104,length+2,bore))
    for y,z in holes:
        s=s.cut(shaft(x-1,y,104+z,length+2,holes_r))
    return s
def add(name,*solids):
    for i,s in enumerate(solids):
        assert s.isValid(),name
        A.append((f'{name}_{i}',s))
# A single load path. Bracing stays on the carriage side of the total force sensor.
base=block(-10,0,-4,327,127,8)
add('fixed_bed',base)
for y in (-44,44):
    rail=block(-12,y,6.5,294,16,13)
    assert rail.distance(base)<1e-7
    add('profile_linear_rail',rail)
    for x in (-40,43):
        seat=block(x,y,20.25,36,24,17.5).cut(rail)
        assert rail.distance(seat)<1e-7
        assert rail.intersect(seat).Volume()<1e-7
        add('rail_carriage',seat)
    for x in (-135,-105,-75,-5,93,125):
        add('rail_screw_head',cq.Solid.makeCylinder(2.5,2,V(x,y,13)))
carriage=block(9,0,35,150,117,12)
add('moving_crossplate',carriage)
add('ball_screw',shaft(-148,0,18,283,5.2))
add('screw_nut',shaft(-22,0,18,34,10.5),block(-5,0,25,32,30,8))
add('fixed_motor',shaft(-185,0,17,29,18),shaft(-155,0,17,18,9),block(-141,0,17.5,17,52,35))
add('fixed_end_bearing',block(134,0,19,13,45,38))
bulkhead=block(87,0,81.5,16,105,81)
assert bulkhead.distance(carriage)<1e-7 and bulkhead.intersect(carriage).Volume()<1e-7
add('moving_bulkhead',bulkhead)
for y in (-39,39):
    rib=cq.Workplane('XZ').polyline([(24,41),(79,41),(79,112)]).close().extrude(7).val().translate((0,y+3.5,0))
    add('bulkhead_gusset',rib)
    for x in (34,69):
        add('gusset_carriage_attachment',cq.Solid.makeCylinder(3.1,2.5,V(x,y,41)))
base_bolts=[(23,0),(0,23),(-23,0),(0,-23)]
add('sensor_mount_base',vertical_flange(95,8,32,0,base_bolts,2.5))
# Representative force transducer package. Sensor rating and supplier interface remain to be specified.
add('load_cell_envelope',vertical_flange(103,33,21,0),vertical_flange(136,8,26,0))
holes=[(14,0),(-14,0),(0,14),(0,-14)]
flange=vertical_flange(144,16,26,9,holes,1.7)
add('V4_adaptor',flange)
all_parts=[]
def place(s):
    return s.rotate((0,0,0),(0,1,0),-90).translate((261,0,104))
for p in sorted(D.glob('*.step')):
    b=cq.importers.importStep(str(p)).val()
    all_parts.append((p.stem,place(b)))
parts=dict(all_parts)
assert len(parts)==84
probe=parts['59_probe_sensor_envelope']
pad=parts['51_pad_0']
support=parts['02_payload_adapter']
sep=support.distance(flange)
assert sep<1e-7 and support.intersect(flange).Volume()<1e-7
for y,z in holes:
    # Rotation maps the source x to global z, and source y to global y.
    g=shaft(144,y,104+z,24,1.68)
    assert support.intersect(g).Volume()<1e-8 and flange.intersect(g).Volume()<1e-8
for name,b in all_parts:
    if b.BoundingBox().xmin<160:
        assert b.intersect(flange).Volume()<1e-7,name
assert abs(probe.BoundingBox().xmax-pad.BoundingBox().xmax-2.52199860185707)<1e-7
wall_x=probe.BoundingBox().xmax+1.4
wall=block(wall_x+4,0,103,8,146,206)
add('adjustable_wall_board_envelope',wall,block(wall_x+37,0,0,80,155,8))
for y in (-56,56):
    brace=cq.Workplane('XZ').polyline([(wall_x+8,4),(wall_x+65,4),(wall_x+8,72)]).close().extrude(7).val().translate((0,y,0))
    add('wall_board_support',brace)
def view(shape,camera):
    ax=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
    alpha=-math.pi/2-math.atan2(-ax.YDirection().Z(),ax.XDirection().Z())
    c,s=math.cos(alpha),math.sin(alpha)
    return [[(c*x-s*y,s*x+c*y) for x,y in pts] for pts,_ in from_cad(project(shape,camera))]
model=cq.Compound.makeCompound([s for _,s in A]+[s for name,s in all_parts if 'coil' not in name])
# Engineering views expose the separate fixed base, moving platform and thrust axis.
(W/'bench_side.json').write_text(json.dumps(view(model,(0,-1,0))))
stage=cq.Compound.makeCompound([s for name,s in A if not name.startswith(('wall_board','adjustable_wall'))])
(W/'bench_iso.json').write_text(json.dumps(view(stage,(-1,-1,1.35))))
cad=cq.Assembly(name='V4_in_series_force_measurement_fixture_proposal')
for i,(name,s) in enumerate(A+all_parts):cad.add(s,name=f"{i:03d}_{name}")
cad.save(str(W/'V4_对中台架装配方案.step'))
(W/'台架接口核对.json').write_text(json.dumps({
 'V4_parts':len(parts),'fixture_and_representative_instrument_parts':len(A),
 'V4_flanges_nominal_separation_mm':sep,'four_V4_mount_holes_diameter_mm':3.4,
 'four_V4_holes_radius_mm':14,'guide_clearance_opening_mm':18,
 'uncompressed_probe_protrusion_mm':probe.BoundingBox().xmax-pad.BoundingBox().xmax,
 'status':'proposed bench geometry; load-cell selection, fasteners and stiffness not validated'
},ensure_ascii=False,indent=2))
print('CAD 轴向贴合、孔位贯通和探头位置通过核对',flush=True)

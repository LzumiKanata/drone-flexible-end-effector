from pathlib import Path
import json,math
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
W=Path(__file__).resolve().parent
src=W.parent/'v2_reference_uav'/'adapt.py'
s=src.read_text().split('\nass=cq.Assembly',1)[0]
# Use the stock CAD and already verified transform; repeat interference check before writing views.
s=s.replace("source=W/'Holybro_X500v2官方机架.step'","source=W.parent/'v2_reference_uav'/'Holybro_X500v2官方机架.step'")
exec(compile(s,__file__,'exec'))

def linework(model,camera):
    d=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
    angle=-math.pi/2-math.atan2(-d.YDirection().Z(),d.XDirection().Z())
    c,s=math.cos(angle),math.sin(angle)
    return [[(c*x-s*y,s*x+c*y) for x,y in pts] for pts,_ in from_cad(project(model,camera))]

def saved_view(key,model,camera):
    (W/f'{key}.json').write_text(json.dumps(linework(model,camera)))
    print(key,flush=True)

workpiece=cq.Compound.makeCompound([s for n,s in all_parts if 'coil' not in n or 'normal_coil' in n])
saved_view('v4_front',workpiece,(.58,-.72,-1.7))
saved_view('spring',parts['13_0_normal_coil'],(1,-.75,.04))
saved_view('probe_side',cq.Compound.makeCompound([s for n,s in all_parts if 'coil' not in n]),(0,-1,0))
model=cq.Compound.makeCompound([s for s in stock if max(dims(s))>=14]+prop_shapes+[
    s for _,s in pieces]+[probe_transform(s) for n,s in all_parts if 'coil' not in n])
saved_view('assembly_front',model,(-1,-.49,.43))

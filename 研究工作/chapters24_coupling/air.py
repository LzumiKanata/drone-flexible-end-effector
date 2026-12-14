from pathlib import Path
import json,math
import cadquery as cq
from OCP.gp import gp_Ax2,gp_Dir,gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_PolyAlgo,HLRBRep_PolyHLRToShape
from OCP.BRepLib import BRepLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
W=Path(__file__).resolve().parent
source=W.parent/'v2_reference_uav'/'adapt.py'
prelude=source.read_text().split('\nass=cq.Assembly',1)[0]
exec(compile(prelude.replace("source=W/'Holybro_X500v2官方机架.step'","source=W.parent/'v2_reference_uav'/'Holybro_X500v2官方机架.step'"),__file__,'exec'))
stock_view=[s for s in stock if max(dims(s))>=16]
shape=cq.Compound.makeCompound(stock_view+prop_shapes+[s for n,s in pieces]+[
    probe_transform(s) for name,s in all_parts if 'coil' not in name])
BRepMesh_IncrementalMesh(shape.wrapped,.24,False,.33,True).Perform()
camera=(-1,.63,.83)
axis=gp_Ax2(gp_Pnt(),gp_Dir(*camera))
projector=HLRAlgo_Projector(axis)
poly=HLRBRep_PolyAlgo()
poly.Load(shape.wrapped)
poly.Projector(projector)
poly.Update()
out=HLRBRep_PolyHLRToShape()
out.Update(poly)
phi=-math.pi/2-math.atan2(-axis.YDirection().Z(),axis.XDirection().Z())
c,s=math.cos(phi),math.sin(phi)
result=[]
for comp in (out.VCompound(),out.Rg1LineVCompound(),out.OutLineVCompound()):
    if comp.IsNull():continue
    BRepLib.BuildCurves3d_s(comp)
    for edge in cq.Shape.cast(comp).Edges():
        u,v=edge.startPoint(),edge.endPoint()
        if (v-u).Length<.35:continue
        result.append([(c*p.x+s*p.y,s*p.x-c*p.y) for p in (u,v)])
assert len(result)>100
(W/'airfront.json').write_text(json.dumps(result))
print('新机架视角',camera,len(result))

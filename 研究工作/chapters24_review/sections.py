from pathlib import Path
import json
import cadquery as cq
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.TopAbs import TopAbs_REVERSED
W=Path(__file__).resolve().parent
CAD=W.parents[1]/'work/final40/cad'
def load(p):
    return cq.importers.importStep(str(p)).val()
normal=['01_upper_mounting_plate','03_axial_carriage','10_0_spring_guide',
        '11_0_lower_spring_seat','12_0_upper_spring_seat','13_0_normal_coil']
plane=cq.Face.makePlane(75,75,(0,27,75),(1,0,0))
clip=cq.Workplane('XY').box(6,25,41).translate((0,27,77.5)).val()
out={}
for name in normal:
    shape=load(CAD/'parts'/f'{name}.step').intersect(clip).intersect(plane)
    polys=[]
    for f in shape.Faces():
        wires=[]
        for w in [f.outerWire()]+f.innerWires():
            exp=BRepTools_WireExplorer(w.wrapped)
            points=[]
            while exp.More():
                edge=cq.Edge(exp.Current())
                count=2 if edge.geomType()=='LINE' else 21
                xyz=[edge.positionAt(j/(count-1)) for j in range(count)]
                if exp.Current().Orientation()==TopAbs_REVERSED:xyz.reverse()
                points.extend([[v.y-27,v.z] for v in xyz])
                exp.Next()
            wires.append(points)
        polys.append(wires)
    assert polys,name
    out[name]=polys
assert len(out['13_0_normal_coil'])>=18
(W/'normal_section.json').write_text(json.dumps(out))
print({k:len(v) for k,v in out.items()})

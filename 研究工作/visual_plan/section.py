from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'work/research/python_deps'))
import cadquery as cq
cad=root/'work/research_v3/cad'
out={}
plane=cq.Face.makePlane(80,80,(0,0,20),(0,1,0))
for path in sorted((cad/'parts').glob('*.step')):
    if not path.name[:2].isdigit() or int(path.name[:2]) not in [50,51,53,54,55,56,57,58,59,60]: continue
    shape=cq.importers.importStep(str(path)).val().intersect(plane)
    polys=[]
    for f in shape.Faces():
        wires=[]
        for w in [f.outerWire()]+f.innerWires():
            # Include every linear corner and sample arcs in topological order.
            from OCP.BRepTools import BRepTools_WireExplorer
            from OCP.TopAbs import TopAbs_REVERSED
            exp=BRepTools_WireExplorer(w.wrapped)
            points=[]
            while exp.More():
                edge=cq.Edge(exp.Current())
                count=2 if edge.geomType()=='LINE' else 25
                xyz=[edge.positionAt(j/(count-1)) for j in range(count)]
                if exp.Current().Orientation()==TopAbs_REVERSED:xyz.reverse()
                points.extend([[v.x,v.z] for v in xyz])
                exp.Next()
            wires.append(points)
        polys.append(wires)
    if polys:out[path.stem]=polys
(root/'work/visual_plan/section.json').write_text(json.dumps(out))
print({k:len(v) for k,v in out.items()})

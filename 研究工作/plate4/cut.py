from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'work/research/python_deps'))
import cadquery as cq
cuts={}
for p in sorted((R/'work/research_v3/cad/parts').glob('*.step')):
 if p.name[:2] not in ['53','54','55']:continue
 sh=cq.importers.importStep(str(p)).val()
 sh=sh.intersect(cq.Workplane('XY').box(40,25,60).translate((0,12.5,22)).val())
 verts,faces=sh.tessellate(.015,.05)
 cuts[p.stem]=[[[v.x*.001,v.y*.001,v.z*.001] for v in verts],faces]
Path('work/plate4/cuts.json').write_text(json.dumps(cuts))

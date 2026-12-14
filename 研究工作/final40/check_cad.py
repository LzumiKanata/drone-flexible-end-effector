from pathlib import Path
import sys,json,itertools
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));import cadquery as cq
ps=[]
for row in json.loads((R/'cad/bom.json').read_text()):
 p=R/'cad/parts'/(row['name']+'.step')
 sh=cq.importers.importStep(str(p)).val();ps.append((p.stem,sh,sh.BoundingBox()))
checks=[]
for (a,x,bx),(b,y,by) in itertools.combinations(ps,2):
 if 'coil' in a or 'coil' in b:continue # spring end seating is separately checked by pitch/solid length
 if any(getattr(bx,k+'max')<=getattr(by,k+'min')+1e-5 or getattr(by,k+'max')<=getattr(bx,k+'min')+1e-5 for k in ['x','y','z']):continue
 v=x.intersect(y).Volume()
 if v>.01:checks.append(dict(a=a,b=b,overlap_mm3=v))
checks.sort(key=lambda x:-x['overlap_mm3']);(R/'cad/interference_review.json').write_text(json.dumps(checks,indent=2));print('Potential overlap pairs',len(checks));print(json.dumps(checks[:15],indent=2))

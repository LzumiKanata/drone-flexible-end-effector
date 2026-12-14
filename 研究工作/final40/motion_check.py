from pathlib import Path
import sys,json,itertools,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));import cadquery as cq
meta=json.load(open(R/'cad/bom.json'));ps=[]
for r in meta:
 if 'coil' not in r['name']:
  sh=cq.importers.importStep(str(R/'cad/parts'/(r['name']+'.step'))).val();ps.append((r['name'],sh,r['module']))
poses=[('home',0,0,0,0,0),('normal_limit',12,0,0,0,0),('x_limit',0,3,0,0,0),('y_limit',0,0,3,0,0),('tilt_x+',0,0,0,12,0),('tilt_x-',0,0,0,-12,0),('tilt_y+',0,0,0,0,12),('tilt_y-',0,0,0,0,-12),('combined',6,2,2,8.485,8.485)]
poses += [('probe_half',0,0,0,0,0),('probe_limit',0,0,0,0,0)]
out=[]
for label,z,x,y,rx,ry in poses:
 shapes=[]
 for name,sh,mod in ps:
  if mod=='probe_carriage':sh=sh.translate((0,0,2.8 if label=='probe_half' else 5 if label=='probe_limit' else 0))
  if mod in ['tilt_xy','probe_carriage']:sh=sh.rotate((0,0,25),(0,1,25),ry).rotate((0,0,25),(1,0,25),rx)
  if mod=='tilt_x':sh=sh.rotate((0,0,25),(1,0,25),rx)
  if mod!='fixed':sh=sh.translate((x if mod in ['x_carriage','y_carriage','tilt_x','tilt_xy','probe_carriage'] else 0,y if mod in ['y_carriage','tilt_x','tilt_xy','probe_carriage'] else 0,z))
  shapes.append((name,sh,mod,sh.BoundingBox()))
 collisions=[]
 for (a,sa,ma,ba),(b,sb,mb,bb) in itertools.combinations(shapes,2):
  if ma==mb:continue
  if any(getattr(ba,k+'max')<=getattr(bb,k+'min')+1e-5 or getattr(bb,k+'max')<=getattr(ba,k+'min')+1e-5 for k in ['x','y','z']):continue
  v=sa.intersect(sb).Volume()
  if v>.02:collisions.append(dict(a=a,b=b,mm3=v))
 out.append(dict(pose=label,overlaps=collisions));print(label,len(collisions),flush=True)
(R/'cad/motion_checks.json').write_text(json.dumps(out,indent=2))

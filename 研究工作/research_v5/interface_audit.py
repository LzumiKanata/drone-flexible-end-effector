"""Direct replacement check with a fixed probe-tip datum, not a new integrated assembly."""
from pathlib import Path
import sys,json,itertools,math
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'));import cadquery as cq
V=R.parent/'final40/cad';B=R/'cam_cartridge_b';original=[];candidate=[]
for row in json.loads((V/'bom.json').read_text()):
 if row['name'][:2].isdigit() and 53<=int(row['name'][:2])<=60:continue
 if 'coil' in row['name']:continue
 shape=cq.importers.importStep(str(V/'parts'/(row['name']+'.step'))).val();original.append((row['name'],shape,shape.BoundingBox()))
for row in json.loads((B/'bom.json').read_text()):
 if row['module']=='spring':continue
 candidate.append((row['name'],cq.importers.importStep(str(B/'parts'/(row['name']+'.step'))).val()))
oldtip=12-2.52199860185707;shift=oldtip-3.;out=[]
for deg in [0,30,60,90]:
 overlaps=[]
 for name,sh in candidate:
  sh=sh.rotate((0,0,0),(0,0,1),deg).translate((0,0,shift));bb=sh.BoundingBox()
  for oname,old,ob in original:
   if any(getattr(bb,k+'max')<=getattr(ob,k+'min')+1e-5 or getattr(ob,k+'max')<=getattr(bb,k+'min')+1e-5 for k in ['x','y','z']):continue
   volume=sh.intersect(old).Volume()
   if volume>.01:overlaps.append(dict(candidate_part=name,original_part=oname,overlap_mm3=volume))
 out.append(dict(mount_rotation_deg=deg,probe_tip_aligned=True,z_translation_mm=shift,overlaps=sorted(overlaps,key=lambda x:-x['overlap_mm3'])))
 print('placement',deg,'overlap pairs',len(overlaps),flush=True)
(R/'interface_audit.json').write_text(json.dumps(dict(method='Four nominal clocking angles with the free probe tip aligned to V4; excludes deformable coils',checks=out,conclusion='Not a drop-in replacement at tested placements' if all(o['overlaps'] for o in out) else 'At least one tested placement nominally clear; further motion checks required',limits='Does not exhaust all translations/orientations or redesign options'),indent=2))

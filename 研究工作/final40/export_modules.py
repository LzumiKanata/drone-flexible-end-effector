from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import ezdxf
cad=R/'cad'
rows=json.loads((cad/'bom.json').read_text())
for stem,minimum in [('ProbeCartridge_V4',53),('ContactHead_V4',50)]:
 assembly=cq.Assembly(name=stem)
 for row in rows:
  name=row['name']
  if not name[:2].isdigit() or not minimum<=int(name[:2])<=60:continue
  sh=cq.importers.importStep(str(cad/'parts'/(name+'.step'))).val()
  assembly.add(sh,name=name)
 assembly.save(str(cad/(stem+'.step')))
 print(stem,len(assembly.objects)-1)
profile=list(csv.DictReader((R.parent/'research_v3/results/cam_pitch_curve.csv').open()))
points=[(float(r['pitch_x_mm']),float(r['pitch_y_mm']),0.) for r in profile if r['working']=='True']
edge=cq.Edge.makeSpline([cq.Vector(*p) for p in points])
cq.exporters.export(edge,str(cad/'CamWorkingPitchCurve.step'))
d=ezdxf.new('R2010');d.units=4
d.layers.new('PITCH_REFERENCE',dxfattribs={'color':3})
d.modelspace().add_lwpolyline([(x,y) for x,y,z in points],dxfattribs={'layer':'PITCH_REFERENCE'})
d.saveas(cad/'CamWorkingPitchCurve.dxf')
# Exact axial cross section from B-rep intersections, no artistic geometry.
face=cq.Face.makePlane(80,80,(0,0,20),(0,1,0))
sections=[]
for row in rows:
 if row['name'][:2] in ['53','54','55','56','57','58','59','60']:
  sh=cq.importers.importStep(str(cad/'parts'/(row['name']+'.step'))).val()
  sections.append(sh.intersect(face))
projection=cq.exporters.getSVG(cq.Compound.makeCompound(sections),opts={'projectionDir':(0,-1,0),'width':1200,'height':1000,'marginLeft':80,'marginTop':45,'showAxes':False,'showHidden':False,'strokeWidth':.025})
(R/'figures/section.svg').write_text(projection)
print('Cam working pitch curve and axial B-rep section exported')

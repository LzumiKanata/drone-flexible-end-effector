from pathlib import Path
import sys
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'python_deps'));import cadquery as cq
ss=[]
for p in (R/'cad/parts').glob('*.step'):
 if 'coil' not in p.stem:ss.extend(cq.importers.importStep(str(p)).vals())
for label,vec in [('front',(0,-1,0)),('side',(1,0,0)),('top',(0,0,1))]:
 s=cq.exporters.getSVG(cq.Compound.makeCompound(ss),opts={'projectionDir':vec,'width':1200,'height':1200,'marginLeft':30,'marginTop':30,'showAxes':False,'showHidden':False,'strokeWidth':.3})
 (R/'cad'/(label+'.svg')).write_text(s);print(label,flush=True)

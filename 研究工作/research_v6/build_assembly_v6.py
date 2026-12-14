"""Export an independent V6 assembly; never overwrite the meeting snapshot."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
source=R.parent/'final40/cad';rows=json.loads((source/'bom.json').read_text())
assembly=cq.Assembly(name='BridgePassiveContact_V6_ConnectivityRevision')
colors={'Al':(.63,.69,.75),'Steel':(.27,.31,.35),'Spring':(.72,.47,.16),'Polymer':(.10,.40,.48),'Rubber':(.14,.16,.18),'Sensor':(.24,.30,.40)}
for row in rows:
 p=R/'outer_gimbal_h6p0.step' if row['name']=='41_outer_gimbal' else source/'parts'/(row['name']+'.step')
 s=cq.importers.importStep(str(p)).val();assert s.isValid() and len(s.Solids())==1,row['name']
 assembly.add(s,name=row['name'],color=cq.Color(*colors[row['material']]))
 if row['name']=='41_outer_gimbal':row.update(volume_mm3=s.Volume(),geometric_mass_g=s.Volume()*.0027,note='V6: 6mm axial height, same bores; geometry candidate, strength unverified')
dest=R/'BridgePassiveContact_V6_ConnectivityRevision.step';assembly.save(str(dest))
owner='\\X2\\'+'项目团队'.encode('utf-16-be').hex().upper()+'\\X0\\'
text=dest.read_text();dest.write_text(text.replace("('Author')","('"+owner+"')",1))
check=cq.importers.importStep(str(dest)).val();assert check.isValid() and len(check.Solids())==84
(R/'bom_v6.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print('84个命名组件、84个单体连通零件，STEP重开有效。')

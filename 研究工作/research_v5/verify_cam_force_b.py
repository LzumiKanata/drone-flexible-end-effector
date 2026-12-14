"""Independent torque/contact-normal check using the actual interpolated CAD edge."""
from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
O=R/'cam_cartridge_b';P=json.loads((O/'parameters.json').read_text());rows=list(csv.DictReader((O/'working_profile.csv').open()))
curve=cq.Edge.makeSpline([cq.Vector(float(v['profile_u_mm']),float(v['profile_v_mm']),0) for v in rows]);cq.exporters.export(curve,str(O/'WorkingCamEdge.step'))
checks=[]
for row in rows[::20]:
 point=cq.Vector(float(row['profile_u_mm']),float(row['profile_v_mm']),0);t=curve.paramAt(point);tangent=curve.tangentAt(t,mode='parameter');n=np.array([tangent.y,-tangent.x]);n/=np.linalg.norm(n)
 pitch=np.array([float(row['pitch_u_mm']),float(row['pitch_v_mm'])]);pc=np.array([point.x,point.y]);e=pitch/np.linalg.norm(pitch)
 lever=abs(pc[0]*n[1]-pc[1]*n[0]);torque=P['spring_k_Nm_rad']*(P['initial_spring_angle_rad']+float(row['cam_angle_rad']))*1000
 reconstructed=torque*abs(n@e)/lever;target=float(row['force_N']);err=abs(reconstructed-target)/target
 checks.append(dict(retraction_mm=float(row['retraction_mm']),target_N=target,from_CAD_normal_N=float(reconstructed),relative_error=float(err),contact_normal_perpendicularity=float(abs(n@np.array([tangent.x,tangent.y])))))
assert max(v['relative_error'] for v in checks)<.001
(O/'force_from_CAD_normals.json').write_text(json.dumps(checks,indent=2));print('CAD轮廓法向重建力最大相对差',max(v['relative_error'] for v in checks))

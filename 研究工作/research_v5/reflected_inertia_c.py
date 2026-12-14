"""CAD-derived rotating inertia of B and its transmission to the plunger coordinate.
This is a local mechanism calculation, not a validated integrated UAV dynamics model.
"""
from pathlib import Path
import sys,json,csv
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
import cadquery as cq
import numpy as np
B=R/'cam_cartridge_c';P=json.loads((B/'parameters.json').read_text());rows=json.loads((B/'bom.json').read_text());DENS={'Steel':.00785,'Al':.0027,'Spring':.00785,'Polymer':.00125,'Sensor':.0027};rot=[];plunger=[]
for row in rows:
 if row['module'] not in ['cam','plunger']:continue
 sh=cq.importers.importStep(str(B/'parts'/(row['name']+'.step'))).val();rho=DENS[row['material']];mass=sh.Volume()*rho/1000;cm=np.array(sh.Center().toTuple())*.001
 Ic=np.array(cq.Shape.matrixOfInertia(sh))*rho*1e-9
 if row['module']=='cam':rot.append(dict(name=row['name'],mass_kg=mass,axis_y_inertia_kg_m2=float(Ic[1,1]+mass*(cm[0]**2+(cm[2]-.036)**2))))
 else:plunger.append(dict(name=row['name'],mass_kg=mass))
J=sum(v['axis_y_inertia_kg_m2'] for v in rot);mp=sum(v['mass_kg'] for v in plunger)
r=np.linspace(0,.004,401);F=P['preload_N']+P['slope_N_m']*r;k=P['spring_k_Nm_rad'];th=np.sqrt(P['initial_spring_angle_rad']**2+2*(P['preload_N']*r+.5*P['slope_N_m']*r*r)/k)
a=F/(k*th);ap=P['slope_N_m']/(k*th)-F*a/(k*th**2);meq=J*a*a
summary=dict(rotating_parts=rot,plunger_parts=plunger,cam_axis_inertia_kg_m2=J,physical_plunger_mass_kg=mp,reflected_mass_min_kg=float(meq.min()),reflected_mass_max_kg=float(meq.max()),reflected_to_physical_mass_range=[float(meq.min()/mp),float(meq.max()/mp)],coordinate_relation='r=z_carrier-z_probe; cam absolute rotation about Y is phi(r)-psi_x',kinetic_term='T_cam = 0.5*Jcam*(phi_prime(r)*r_dot-psi_x_dot)^2',mass_matrix_update='M += Jcam*b*b^T, b=phi_prime*e_r-e_psi_x',convective_term='c_cam=Jcam*b*phi_second*r_dot^2',limitations=['Only cam-axis rotation and plunger physical mass are extracted here; complete assembly kinematics and inertia remain required','Earlier common-inertia force-law comparisons intentionally omitted this rotational inertia and cannot represent actual B dynamics','Bearing inertia, rotor compliance and support deformation not included','Not a measured effective mass or proof of performance'])
(R/'reflected_inertia_summary_c.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
with (R/'reflected_inertia_c.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['retraction_mm','dphi_dr_rad_m','d2phi_dr2_rad_m2','reflected_mass_kg','physical_plunger_mass_kg']);w.writerows(zip(r*1000,a,ap,meq,np.full_like(r,mp)))
print(json.dumps(summary,ensure_ascii=False,indent=2))

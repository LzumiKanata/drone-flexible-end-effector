from pathlib import Path
R=Path(__file__).resolve().parent
s=(R/'cam_cartridge_b.py').read_text().replace("OUT=R/'cam_cartridge_b'","OUT=R/'cam_cartridge_c'")
s=s.replace('roller_radius_mm=1.5','roller_radius_mm=2.5').replace("cyl_y(1.5,-1.5,3,21).cut", "cyl_y(2.5,-1.5,3,21).cut")
s=s.replace("r=np.linspace(0,P['stroke_mm'],401)","r=np.linspace(-.05,P['stroke_mm']+.05,411)")
s=s.replace('phi=theta-theta[0]','phi=theta-P[\'initial_spring_angle_rad\']')
s=s.replace("P.update(max_working_pressure_deg=float(max(pressure))", "P.update(profile_overtravel_mm=[-.05,4.05],max_working_pressure_deg=float(max(pressure[(r>=-1e-8)&(r<=4+1e-8)]))")
s=s.replace("working_angle_deg=float(np.degrees(phi[-1]))", "working_angle_deg=float(np.degrees(np.interp(4,r,phi)))")
s=s.replace("Candidate B: D torque connection, supported torsion legs, studs and retention added; checks and material validation still required", "Candidate C: 2.5mm roller and compensated cam, small profile overtravel added; interface/material/finite sweep validation remains")
(R/'cam_cartridge_c.py').write_text(s)
for src,dst in [('check_cam_cartridge_b.py','check_cam_cartridge_c.py'),('verify_cam_force_b.py','verify_cam_force_c.py'),('render_cam_b.py','render_cam_c.py')]:
 t=(R/src).read_text().replace("cam_cartridge_b","cam_cartridge_c").replace('近恒力探头_B_','近恒力探头_C_');(R/dst).write_text(t)

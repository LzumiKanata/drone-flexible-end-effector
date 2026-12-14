from pathlib import Path
p=Path(__file__).resolve().parent/'cam_cartridge.py';s=p.read_text().replace('P=dict(preload_N=.98,','P=dict(preload_N=.956,')
# Preserve the previous candidate separately; all new output goes to a new native CAD directory.
s=s.replace("OUT=R/'cam_cartridge'","OUT=R/'cam_cartridge_b'")
s=s.replace("local=cq.Workplane().add(sector).union(cq.Workplane('XY').circle(4.1).extrude(3)).cut(cq.Workplane('XY').circle(1.55).extrude(3))","local=cq.Workplane().add(sector).union(cq.Workplane('XY').circle(4.1).extrude(3))")
s=s.replace("add('01_working_cam',mapcam(local),'Steel','cam')", """# D bore and matching local D shaft transmit torque; clearance is an assumption.
d_bore=cyl_y(1.55,-2,10,36).cut(box(4,11,7,3.30,3,32.5).val())
add('01_working_cam',mapcam(local).cut(d_bore),'Steel','cam')""")
s=s.replace("add('02_cam_shaft',cyl_y(1.5,-10,20,36),'Steel','cam')", "add('02_cam_shaft',cyl_y(1.5,-10.8,22.3,36).cut(box(4,10.5,7,3.25,3,32.5).val()),'Steel','cam')")
# Spring drive plate has its own plane, clear of the deforming coil; widen only the back housing accordingly.
s=s.replace("for y in [-8.5,6.5]:", "for y in [-8.5,8.8]:")
s=s.replace("cyl_y(2,-6.4,12.8,z,x).cut(cyl_y(1.25,-6.5,13,z,x))", "cyl_y(2,-6.5,15.3,z,x).cut(cyl_y(1.25,-6.6,15.5,z,x))")
s=s.replace("box(22,13,4,0,0,12)", "box(22,15.3,4,0,1.15,12)")
s=s.replace("for y in [-5,5]:\n  stop=box(2,3,2,x,y,22)","for y in [-5,6.15]:\n  stop=box(2,3 if y<0 else 5.3,2,x,y,22)")
start=s.index('# Torsion spring geometry');end=s.index('assembly=cq.Assembly',start)
new='''# Torsion spring with two explicitly supported legs; spring shape is the nominal loaded geometry.
# Nominal rate relation E*d^4/(64*D*n) is in N mm/rad; hooks/end compliance and strength need calibration.
E=190000.;D=5.2;nt=4.;wire_d=(64*D*nt*(P['spring_k_Nm_rad']*1000)/E)**.25
helix=cq.Wire.makeHelix(.55,2.2,D/2)
coil=cq.Workplane('XZ').center(D/2,0).circle(wire_d/2).sweep(cq.Workplane().add(helix),isFrenet=True).val()
coil=coil.rotate((0,0,0),(1,0,0),90).translate((0,5.6,36))
# Fixed leg lies beside the coil. The second leg bends to the separate drive plate.
fixedleg=cq.Solid.makeCylinder(wire_d/2,5,cq.Vector(2.6,3.4,36),cq.Vector(0,0,1))
# Generous 2mm centreline bend radius, derived in the YZ plane.
a=cq.Vector(2.6,5.6,36);b=cq.Vector(2.6,5.6,38)
mid=cq.Vector(2.6,7.6-2/2**.5,38+2/2**.5);c0=cq.Vector(2.6,7.6,40);d=cq.Vector(2.6,8.05,40)
path=cq.Wire.assembleEdges([cq.Edge.makeLine(a,b),cq.Edge.makeThreePointArc(b,mid,c0),cq.Edge.makeLine(c0,d)])
leg=cq.Workplane('XY',origin=a.toTuple()).circle(wire_d/2).sweep(cq.Workplane().add(path),isFrenet=True).val()
add('20_torsion_spring',cq.Compound.makeCompound([coil,fixedleg,leg]),'Spring','spring')
# Fixed leg's end is supported in a hole in the anchor; actual fit/fatigue remains to be checked.
anchor=box(2,1.4,2,2.6,3.4,40).cut(cq.Solid.makeCylinder(wire_d/2+.025,2.4,cq.Vector(2.6,3.4,39.8),cq.Vector(0,0,1)))
anchor=anchor.union(box(2,4.7,1,2.6,6.45,41))
add('21_spring_anchor',anchor,'Al','fixed')
# Separate D-drive plate: two radial ligaments and an end-leg hole.
arm=cq.Workplane().add(cyl_y(2.5,7.3,.7,36)).union(box(3.5,.7,4.8,1.2,7.65,36))
arm=arm.cut(d_bore).cut(cyl_y(wire_d/2+.025,7.2,1,40,2.6))
add('22_spring_drive_arm',arm,'Steel','cam')
# Axial retention collars carry no spring torque; separate D fits carry torque.
for y in [-9.1,10.8]:
 collar=cyl_y(2.5,y,.6,36).cut(cyl_y(1.53,y-.1,.8,36))
 add(f'23_shaft_retaining_collar_{y}',collar,'Steel','cam')
# Through-studs, heads and nuts close the spacer/side-plate fastening chain.
for x in [-13,13]:
 for z in [15,49]:
  head=cq.Workplane('XY').polygon(6,4).extrude(1.5).val().rotate((0,0,0),(1,0,0),-90).translate((x,-10,z))
  stud=cyl_y(1.0,-10,22,z,x).fuse(head)
  nut=cq.Workplane('XY').polygon(6,4).extrude(1.2).val().rotate((0,0,0),(1,0,0),-90).translate((x,10.8,z)).cut(cyl_y(1.02,10.7,1.4,z,x))
  add(f'30_tie_stud_{x}_{z}',stud,'Steel','fixed');add(f'32_tie_nut_{x}_{z}',nut,'Steel','fixed')
P['torsion_wire_nominal_mm']=wire_d;P['torsion_coil_mean_d_mm']=D;P['torsion_active_turns']=nt
P['torsion_wire_modulus_assumption_MPa']=E
P['torsion_max_nominal_torque_Nmm']=P['spring_k_Nm_rad']*(P['initial_spring_angle_rad']+float(phi[-1]))*1000
C=D/wire_d;Ki=(4*C*C-C-1)/(4*C*(C-1))
P['torsion_nominal_peak_wire_bending_MPa']=Ki*32*P['torsion_max_nominal_torque_Nmm']/(math.pi*wire_d**3)
P['strength_status']='Stress estimate only; no allowable stress, fatigue certification, end-leg stiffness or manufacturing tolerance yet'
'''
s=s[:start]+new+s[end:]
s=s.replace("package_envelope_mm=[34,20,49]","package_envelope_mm=[34,23,49]")
s=s.replace("status='Candidate: spring anchoring, keyed connection, fasteners and full assembly checks remain open'", "status='Candidate B: D torque connection, supported torsion legs, studs and retention added; checks and material validation still required'")
p.with_name('cam_cartridge_b.py').write_text(s)

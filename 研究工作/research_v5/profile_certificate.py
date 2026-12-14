"""Interval bounds for the analytical cam profile, not the CAD spline tolerance or manufacture."""
from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent/'research/python_deps'))
sys.path.insert(0,str(R/'deps'))
from mpmath import iv
from decimal import Decimal
iv.dps=30
lo=lambda x:float(x.a);hi=lambda x:float(x.b)
kmin=1e9;kmax=0;factor=1e9;hubmargin=1e9
for i in range(410):
 r=iv.mpf([str(Decimal('-.05')+Decimal(i)/100),str(Decimal('-.05')+Decimal(i+1)/100)])
 rho=15-r;F=iv.mpf('.956')+iv.mpf('.02')*r
 th=iv.sqrt(iv.mpf('.36')+2*(iv.mpf('.000956')*r+iv.mpf('.00001')*r*r)/iv.mpf('.003'))
 a=F/(3*th);ap=iv.mpf('-.892336')/(9*th**3)
 speed=iv.sqrt(1+rho*rho*a*a)
 curv=(2*a-rho*ap+rho*rho*a**3)/speed**3
 support=rho*rho*a/speed-iv.mpf('2.5')
 kmin=min(kmin,lo(curv));kmax=max(kmax,hi(curv));factor=min(factor,lo(1-iv.mpf('2.5')*curv));hubmargin=min(hubmargin,lo(support-iv.mpf('4.1')))
assert kmin>0 and factor>0 and hubmargin>0
# Rotation of tangent is monotone since curvature is positive; endpoint angle span <pi.
import math
from decimal import Decimal
r0,r1=-.05,4.05
def tangent_angle(r):
 th=math.sqrt(.36+2*(.000956*r+.00001*r*r)/.003);a=(.956+.02*r)/(3*th)
 return th-.6+math.pi-math.atan((15-r)*a)
turn=tangent_angle(r1)-tangent_angle(r0);assert turn<math.pi
report=dict(interval_mm=[-.05,4.05],subinterval_count=410,interval_arithmetic_decimal_precision=30,pitch_curvature_lower_per_mm=kmin,pitch_curvature_upper_per_mm=kmax,roller_offset_regular_factor_lower=factor,hub_inside_support_halfplanes_margin_lower_mm=hubmargin,tangent_turn_deg=turn*180/math.pi,meaning='Analytical flank has positive curvature, regular inward roller offset and a supporting tangent separating the roller from the cam hub/closure over the bounded interval',limitations=['Certificate concerns the analytical synthesized profile; it does not bound interpolation error of the exported B-spline','Other assembly pairs, deformation, clearance/tolerance and manufacture are separate checks','Tangent turn is evaluated numerically at endpoints; positive curvature has interval bounds'])
(R/'profile_certificate.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))

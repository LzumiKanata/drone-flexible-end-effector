from pathlib import Path
import sys,json
R=Path(__file__).resolve().parent
# Native Veusz document helpers only; figure rendering is done by Veusz and Inkscape.
exec((R.parent/'final40/charts.py').read_text().split('F=np.linspace')[0])
S=json.loads((R/'friction_budget_summary.json').read_text());sl=np.linspace(0,60,121);opt=(2-1.1*sl*.004)/2;bo=.9*opt-.8;fixed=np.minimum(.9*.98-.8,1.2-1.1*(.98+sl*.004))
s=begin()+dataset('slope',sl)+dataset('balanced',bo)+dataset('fixed',fixed)
x=np.linspace(0,.12,121);y=np.linspace(0,.012,121);margin=S['slope20_minimax']['quasistatic_additional_error_budget_N']-.02-S['shaft_torque_coefficient_max_per_mm']*x[None,:]-S['roller_torque_coefficient_max_per_mm']*y[:,None]
s+=f"SetData2D('margin', {margin.tolist()!r}, xrange=(0,.12), yrange=(0,.012))\n"
s=startpage(s,2);s=panel(s,'preload','恢复力斜率 / (N/m)','双向附加误差预算 / N',(0,60),(-.05,.12))
s=xy(s,'balanced','slope','balanced',COL[2],'平衡预紧值')
s=xy(s,'fixed','slope','fixed',COL[1],'固定预紧 0.98 N')
s+="Add('function', name='zero', function='0')\nTo('zero')\n"+set_('Line/color','#687B86')+set_('Line/style','dashed')+"To('..')\n";s=key(s)+"To('..')\n"
s=panel(s,'bearings','凸轮轴轴承损失扭矩 / (N mm)','滚子轴承损失扭矩 / (N mm)',(0,.12),(0,.012))
s+=set_('rightMargin','1.05cm')
# Explicit zero-budget boundary computed from the same analytical inequality.
s+=dataset('boundary_x',x)+dataset('boundary_y',(S['slope20_minimax']['quasistatic_additional_error_budget_N']-.02-S['shaft_torque_coefficient_max_per_mm']*x)/S['roller_torque_coefficient_max_per_mm'])
s=xy(s,'zero_budget','boundary_x','boundary_y','#FFFFFF','余量 = 0')
s+="Add('colorbar', name='colorbar', image='reserve')\nTo('colorbar')\n"+set_('direction','vertical')+set_('horzPosn','right')+set_('vertPosn','top')+set_('width','.25cm')+set_('height','6cm')+set_('label','剩余预算 / N')+set_('Label/size','9pt')+set_('TickLabels/size','8pt')+"To('..')\n"
s+="Add('image', name='reserve', data='margin', min=-.085, max=.045, colorMap='viridis')\n"
write('摩擦预算与预紧优化',s)
print(OUT/'摩擦预算与预紧优化.vsz')

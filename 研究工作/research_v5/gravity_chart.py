from pathlib import Path
import sys,csv,json
R=Path(__file__).resolve().parent
exec((R.parent/'final40/charts.py').read_text().split('F=np.linspace')[0])
OUT=R/'gravity';S=json.loads((OUT/'summary.json').read_text())
rs=list(csv.DictReader((OUT/'residual_gravity_band.csv').open()))
s=begin()+set_('width','20cm')+set_('height','11cm')
for ds,col in [('g','residual_gravity_N'),('lo','lower_N_m'),('hi','upper_N_m')]:s+=dataset(ds,[float(r[col]) for r in rs])
rs=list(csv.DictReader((OUT/'wall_roll_boundary.csv').open()))
for ds,col in [('roll','roll_deg'),('gx','gravity_ux_N'),('gy','gravity_uy_N'),('gnorm','gravity_norm_N')]:s+=dataset(ds,[float(r[col]) for r in rs])
s=startpage(s,2);s=panel(s,'roll','重力在壁面内的方向 / °','关节等效重力 / N',(0,360),(-1,1.1))
s=xy(s,'xload','roll','gx',COL[0],'x关节分量');s=xy(s,'yload','roll','gy',COL[1],'y关节分量');s=xy(s,'norm','roll','gnorm',COL[2],'两关节载荷范数')
s=key(s)+"To('..')\n";s=panel(s,'band','补偿后残余重力界 / N','名义切向刚度 / (N/m)',(0,.9),(100,1000))
s=xy(s,'lower','g','lo',COL[0],'抗扰与挠度要求下界');s=xy(s,'upper','g','hi',COL[1],'壁面保摩擦要求上界')
s+=dataset('critx',[S['maximum_residual_gravity_for_reoptimized_band_N']]*2)+dataset('crity',[100,1000])
s=xy(s,'critical','critx','crity',COL[2],'残余载荷临界 0.074 N',style='dashed');s=key(s)
write('壁面重力与刚度边界',s)
print(OUT/'壁面重力与刚度边界.vsz')

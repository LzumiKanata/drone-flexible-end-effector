"""Bind observations and labels to the unmodified widget tree of the official Veusz boxplot example."""
from pathlib import Path
import csv,re,statistics
P=Path('outputs/机械与研究图版')
src=Path('/private/tmp/quan_veusz4/Veusz.app/Contents/Resources/examples/boxplot.vsz').read_text()
raw=list(csv.DictReader(open('outputs/模型图表规划/四组配对工况.csv',encoding='utf-8-sig')))
for stem,y in [('01_稳定接触力','稳定段平均探头力 / N'),('02_初触峰值','探头瞬态峰值 / N'),('03_突出量敏感性','配对稳定力差 / N')]:
 t=src
 for i,law in enumerate(['线性','近恒力'],1):
  pairs={}
  for r in raw:
   if r['law']==law:pairs.setdefault(int(r['id']),{})[round(float(r['gap_mm']),3)]=r
  assert len(pairs)==96 and all(len(pair)==2 for pair in pairs.values())
  vals=[float(pair[2.522]['steady']) if stem[:2]=='01' else float(pair[2.522]['peak']) if stem[:2]=='02' else float(pair[2.522]['steady'])-float(pair[1.2]['steady']) for pair in pairs.values()]
  t=re.sub(r"(?<=d"+str(i)+r"\(numeric\)',\x27\x27\x27\n).*?(?=\n\x27\x27\x27)",'\n'.join(map(str,vals)),t,flags=re.S)
  print(stem,law,min(vals),statistics.median(vals),max(vals))
 for a,b in [('Arial','Heiti SC'),('18pt','12pt'),('12cm','8.4cm'),('1.3cm','1.65cm'),('0.2cm','0.48cm'),('#fffeea','white'),("u'blue'","u'#006D70'"),("u'magenta'","u'#AA5925'"),('Number of insects',y),('Bees','线性芯'),('Butterflys','近恒力芯')]:t=t.replace(a,b)
 (P/(stem+'.vsz')).write_text(t)

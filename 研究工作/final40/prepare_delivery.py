from pathlib import Path
from pypdf import PdfReader,PdfWriter
from PIL import Image,ImageChops
import sys,shutil,json,subprocess
R=Path(__file__).resolve().parent;ROOT=R.parents[1];sys.path.insert(0,str(R));from content import PAGES
items=[x for _,rows in PAGES for x in rows if x[0]=='image'];assert len(items)==18
final=R/'render_final';old=R/'render3'
assert len(PdfReader(final/'创新项目申报书_40页完整版.pdf').pages)==40
changed=[]
for i in range(1,41):
 a=Image.open(old/f'page-{i}.png');b=Image.open(final/f'page-{i}.png')
 if ImageChops.difference(a.convert('RGB'),b.convert('RGB')).getbbox():changed.append(i)
print('CHANGED_PAGES',changed)
# Review sheet only for the pages affected by final polishing.
for k in range(0,len(changed),4):
 sheet=Image.new('RGB',(1818,2634),'#eeeeee')
 from PIL import ImageDraw
 d=ImageDraw.Draw(sheet)
 for j,i in enumerate(changed[k:k+4]):
  im=Image.open(final/f'page-{i}.png');xx=(j%2)*909;yy=(j//2)*1317
  d.text((xx+15,yy+5),f'Final page {i}',fill='black');sheet.paste(im,(xx,yy+30))
 sheet.save(final/f'review-{k//4+1}.jpg',quality=88)
# Archive superseded generated deliverables, keeping original user inputs intact.
archive=R/'previous_delivery';archive.mkdir(exist_ok=True)
o=ROOT/'outputs';fdir=o/'05_新版图稿'
for p in list(fdir.iterdir()):
 if p.name.startswith(('A_','B_','结构与结果图版')):shutil.move(str(p),str(archive/p.name))
p=o/'01_申报书/申报表_待修订.docx'
if p.exists():shutil.move(str(p),str(archive/p.name))
shutil.copy2(final/'创新项目申报书_40页完整版.pdf',o/'01_申报书/创新项目申报书_40页完整版.pdf')
# Exact native software export for each figure. Seven pages come from Keynote; the rest from Veusz SVG via Inkscape.
plate_map={'01_application':0,'09_load_path':1,'13_dof_model':2,'workflow':3,'assembly':4,'section':5,'variants':6}
reader=PdfReader(R/'工程与流程图源.pdf')
figdir=fdir/'申报书18幅图';figdir.mkdir(exist_ok=True)
ink='/private/tmp/bridge_inkscape_mount/Inkscape.app/Contents/MacOS/inkscape'
for n,entry in enumerate(items,1):
 stem=entry[1];src=R/'figures'/stem
 if stem in plate_map:
  w=PdfWriter();w.add_page(reader.pages[plate_map[stem]])
  with src.with_suffix('.pdf').open('wb') as ff:w.write(ff)
 else:
  subprocess.run([ink,str(src.with_suffix('.svg')),'--export-filename='+str(src.with_suffix('.pdf'))],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 for ext in ['.png','.pdf']:shutil.copy2(src.with_suffix(ext),figdir/f'图{n:02d}_{stem}{ext}')
book=PdfWriter()
for e in items:book.append(R/'figures'/(e[1]+'.pdf'))
with (fdir/'申报书18幅图_高清图册.pdf').open('wb') as f:book.write(f)
shutil.copy2(R/'工程与流程图源.key',fdir/'工程与流程图_可编辑.key')
for name in ['probe_friction.csv','probe_friction_summary.json','friction_solver_check.json']:
 shutil.copy2(R/'results'/name,o/'02_研究数据'/name)
models=o/'06_三维与二维模型';models.mkdir(exist_ok=True)
for name in ['BridgePassiveContact_V4.step','ProbeCartridge_V4.step','ContactHead_V4.step','CamWorkingPitchCurve.step','CamWorkingPitchCurve.dxf','parameters.json','bill_of_materials.csv','front.svg','side.svg','top.svg','motion_checks.json']:
 shutil.copy2(R/'cad'/name,models/name)
shutil.copy2(R/'cad/scene_assembly.blend',models/'柔顺末端_V4_渲染场景.blend')
(R/'final_review.json').write_text(json.dumps({'pages':40,'figures':18,'changed_pages':changed,'all_other_pages_pixel_identical':True},ensure_ascii=False,indent=2))
print('DELIVERY_PREPARED')

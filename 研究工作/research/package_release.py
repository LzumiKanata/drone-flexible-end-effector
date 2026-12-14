from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,hashlib,csv,shutil

R=Path(__file__).resolve().parent;O=R.parent.parent/'outputs'
files={}
def add(p,name):
 assert p.is_file(),p
 files[name]=p

add(R/'README.md','README.md')
for name in ['study.py','verify.py','cad_model.py','check_cad.py','motion_check.py','blender_render.py','figures.py','mechanics_figure.py','compose_cad_figures.py','requirements.txt']:
 add(R/name,'research/'+name)
for p in (R/'results').iterdir():
 if p.is_file() and not p.name.startswith('debug_') and p.suffix in ['.json','.csv','.npz']:add(p,'research/results/'+p.name)
for p in (R/'cad').iterdir():
 if p.is_file() and p.suffix in ['.step','.json','.csv','.svg','.png','.blend']:add(p,'research/cad/'+p.name)
for p in (R/'cad/parts').glob('*.step'):add(p,'research/cad/parts/'+p.name)
for p in (R/'figures').iterdir():
 if p.is_file() and p.suffix in ['.png','.pdf','.svg']:add(p,'research/figures/'+p.name)
for name in ['application_build_check.json','application_validation.json']:add(R/name,'validation/'+name)

bom=json.loads((R/'cad/bom.json').read_text());mesh=json.loads((R/'cad/meshes.json').read_text())
assert {x['name'] for x in bom}=={x['name'] for x in mesh}
assert len(bom)==78 and all(x['valid'] for x in bom)
assert len(list((R/'cad/parts').glob('*.step')))==78
assert not json.loads((R/'cad/interference_review.json').read_text())
assert all(not x['overlaps'] for x in json.loads((R/'cad/motion_checks.json').read_text()))
assert (R/'cad/BridgePassiveContact_V2.step').read_bytes().startswith(b'ISO-10303-21;')
assert all((R/'cad'/('scene_'+m+'.blend')).read_bytes().startswith(b'BLENDER') for m in ['assembly','exploded','application'])
rows=list(csv.DictReader((R/'results/holdout_results.csv').open()));s=json.loads((R/'results/summary.json').read_text());assert len(rows)==576
for g,d in s['holdout'].items():assert sum(x['success']=='True' for x in rows if x['group']==g)==d['success']
manifest={n:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for n,p in files.items()}
archive=O/'原创研究_图表与三维模型源文件.zip'
with ZipFile(archive,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for name,p in sorted(files.items()):z.write(p,name)
 z.writestr('validation/manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2))
with ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(files)+1
shutil.copyfile(R/'README.md',O/'原创研究与模型验证说明.md')
report=dict(archive=str(archive.name),files=len(files)+1,archive_bytes=archive.stat().st_size,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),crc_check=True,model_solids=78,motion_poses=9,all_motion_overlap_lists_empty=True,holdout_rows=576,figures=8,final_document_pages=15,visual_review_pages=list(range(1,16)))
(R/'release_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))

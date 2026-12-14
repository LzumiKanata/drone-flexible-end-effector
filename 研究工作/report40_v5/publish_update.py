from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from pypdf import PdfReader,PdfWriter
import sys,json,csv,shutil,hashlib,io
R=Path(__file__).resolve().parent;ROOT=R.parents[1];O=ROOT/'outputs';V=R.parent/'research_v5';sys.path.insert(0,str(R));from content import PAGES
pdf=R/'render_release/创新项目申报书_40页研究深化版.pdf';assert len(PdfReader(pdf).pages)==40
shutil.copy2(pdf,O/'01_申报书'/pdf.name)
for ext in ['.pdf','.svg','.vsz']:shutil.copy2(V/'figures'/('摩擦预算与预紧优化'+ext),R/'figures'/('force_budget'+ext))
items=[e for _,rows in PAGES for e in rows if e[0]=='image'];assert len(items)==18
folder=O/'05_新版图稿/研究深化版18幅图';folder.mkdir(exist_ok=True);book=PdfWriter();mapping=[]
keypages={'01_application':1,'09_load_path':2,'13_dof_model':3,'workflow':4,'assembly':5,'section':6}
for n,e in enumerate(items,1):
 stem=e[1];png=R/'figures'/(stem+'.png');pd=R/'figures'/(stem+'.pdf')
 if not pd.exists():pd=R.parent/'final40/figures'/(stem+'.pdf')
 assert png.exists() and pd.exists(),stem
 for src,ext in [(png,'.png'),(pd,'.pdf')]:shutil.copy2(src,folder/f'图{n:02d}_{stem}{ext}')
 book.append(pd)
 if stem in keypages:editor='Keynote';native=f'work/final40/工程与流程图源.key，第{keypages[stem]}页'
 elif stem=='variants_c':editor='Blender / Open CASCADE';native='work/research_v5/cam_cartridge_c/scene_assembly_paper.blend；同目录STEP'
 else:
  editor='Veusz / Inkscape';vp=R/'figures'/(stem+'.vsz')
  if not vp.exists():vp=R.parent/'final40/figures'/(stem+'.vsz')
  native=str(vp.relative_to(ROOT))
 mapping.append([n,e[2],editor,native,str(png.relative_to(ROOT)),hashlib.sha256(png.read_bytes()).hexdigest()])
with (O/'05_新版图稿/研究深化版_18幅高清图册.pdf').open('wb') as f:book.write(f)
with (O/'05_新版图稿/深化版图表与原生源文件对应.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['图号','图注','专业工具','原生源文件','稿件图像来源','图像SHA256']);w.writerows(mapping)
for name in ['profile_certificate.json','reflected_inertia_c.csv','reflected_inertia_summary_c.json']:
 shutil.copy2(V/name,O/'02_研究数据'/name)
# Consolidate the prior portable package with the actual new model/data/report sources.
basezip=O/'03_研究源文件/研究数据_图表与模型源文件.zip'
with ZipFile(basezip) as z:files={n:z.read(n) for n in z.namelist() if n not in ['SHA256.json','README.md','requirements.txt']}
def add(path):
 path=Path(path);files[str(path.relative_to(ROOT))]=path.read_bytes()
for p in V.iterdir():
 if p.is_file() and p.suffix in ['.py','.md','.csv','.json'] and not p.name.startswith('ownership'):add(p)
for sub in ['results','mass_properties','validation','rotor_sizing','cam_cartridge_b','cam_cartridge_c']:
 for p in (V/sub).rglob('*'):
  if p.is_file() and p.suffix not in ['.blend1','.pyc'] and '__pycache__' not in p.parts:add(p)
for p in (V/'figures').iterdir():
 if p.is_file() and p.suffix in ['.vsz','.svg','.pdf','.png']:add(p)
for name in ['content.py','build.py','review_pages.py','visual_review.json','visual_review_final.json']:
 p=R/name
 if p.exists():add(p)
for p in (R/'figures').iterdir():
 if p.is_file():add(p)
for p in (O/'04_研究记录').iterdir():
 if p.is_file():add(p)
add(O/'05_新版图稿/深化版图表与原生源文件对应.csv')
# Safe metadata functions only: never package the previous restore-and-overwrite loop.
files['work/ownership/mark.py']=(ROOT/'work/ownership/mark.py').read_text().split('records=[]')[0].encode()
for name in ['work/final40/build.py','work/report40_v5/build.py']:
 s=files[name].decode().replace("SRC=Path('/Users/projectuser/Downloads/附件1：创新项目申报表.docx')","SRC=R.parents[1]/'inputs/申报表模板.docx'");files[name]=s.encode()
files['requirements.txt']=b'numpy==2.5.5\nscipy==1.18.1\ncadquery==2.6.1\nmpmath==1.3.0\nezdxf\nlxml\npython-docx\npypdf\nPillow\n'
files['README.md']='''# 2026-12-07 研究深化版源文件\n\n对应“创新项目申报书_40页研究深化版”。此包整合前期模型与V5，不必依赖旧源包解压。所有结果是注明假设的数值研究，非实测或飞行数据。\n\n## 当前入口\n\n- work/report40_v5/content.py、build.py：深化稿33个技术主题，原用户模板在inputs中，输出DOCX。最后PDF在已验证字体环境下为40页；其他电脑编辑后应重新检查分页。\n- work/report40_v5/figures：正文18幅PNG，以及本轮惯量、摩擦预算、滚子轮廓的原生Veusz/SVG/PDF。\n- outputs/05_新版图稿/深化版图表与原生源文件对应.csv：逐图映射。六幅工程/流程图使用原Keynote第1–6页；该源文件第7页是未采用的基线旧图。图17改用Blender候选C，未声称其来自更新的Keynote。\n- work/research_v5：预紧/摩擦预算、材料假设传播、原位安装检查、解析曲率区间核对、CAD惯量与新场景计算。\n- work/research_v5/cam_cartridge_c：当前C版33实体STEP、分件、BOM、网格、Blender场景及检查。B版保留作对照。\n- work/research_v5/validation：96新场景×6配置的576次力律计算及独立求解；共同参考惯量不代表实际C整机性能。\n- cam_inertia_pilot.csv/summary：含实际C轴惯量的36次受控先导比较。带ideal_profile名称的文件是尺寸初筛中间记录，不用于深化稿主结论。\n- work/research_v3、work/research：前期共同场景、能量及安装容差研究，分批保存。\n\n## 运行与软件\n\nPython 3.12；本次实际计算库为NumPy 2.5.5、SciPy 1.18.1、CadQuery 2.6.1。新增mpmath 1.3.0区间计算。专业图表使用Veusz 4.2.1及Inkscape 1.4.4，渲染使用Blender 4.5.3，工程示意源为Keynote。软件本体、字体及依赖库不重复分发，按requirements安装到合适环境。脚本中的本地python_deps/deps路径为可选依赖搜索位置。\n\n在解压根目录运行。重算前先备份结果：cad_mass_validation.py约需数分钟，cam_coupled_pilot.py执行受控惯量对照；构建C版用cam_cartridge_c.py，再运行check_cam_cartridge_c.py及verify_cam_force_c.py。profile_certificate.py检查的是解析轮廓，不涵盖CAD样条误差。\n\nVeusz工程内嵌数值，可直接编辑。SVG/PDF用Inkscape导出；Blender场景内含模型网格。Word到PDF需要中文字体与Word或LibreOffice。构建模板路径已改为本包inputs；元数据辅助文件仅保留安全写入函数，未收录旧恢复覆盖循环。\n\n## 尚需验证\n\nC是台架候选，B四个原位朝向与原框架相交，C沿用相同外壳，未完成总装接口适配。离散位置与解析曲率检查不等于完整连续实体、公差和制造验收。扭簧约1 GPa应力尚缺具体材料、端部与疲劳证据。检测头、峰值限值和平台参数仍待落实。高度相关公开稿全文与版本未完全取得，不作全球首次保证。\n'''.encode()
files['版本与验证.json']=json.dumps({'date':'2026-12-07','application_pages':40,'figures':18,'software_versions_verified':{'numpy':'2.5.5','scipy':'1.18.1','cadquery':'2.6.1'},'ownership_text':'项目团队'},ensure_ascii=False,indent=2).encode()
files['SHA256.json']=json.dumps({n:hashlib.sha256(b).hexdigest() for n,b in files.items()},ensure_ascii=False,indent=2).encode()
path=O/'03_研究源文件/研究深化版_数据图表模型源文件_2026-12-07.zip'
with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=4) as z:
 for n,b in sorted(files.items()):
  info=ZipInfo(n);info.compress_type=ZIP_DEFLATED;info.comment=json.dumps({'owner':'项目团队','sha256':hashlib.sha256(b).hexdigest()},ensure_ascii=False).encode();z.writestr(info,b)
with ZipFile(path) as z:assert z.testzip() is None
print('更新完成：18图，合并源包',len(files),'项',path.stat().st_size,'字节')

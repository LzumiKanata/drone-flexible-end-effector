from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,hashlib,sys
R=Path(__file__).resolve().parent;ROOT=R.parents[1];sys.path.insert(0,str(R));from content import PAGES
OUT=ROOT/'outputs';files={}
def add(p,name=None):
 p=Path(p)
 if p.is_file():files[name or str(p.relative_to(ROOT))]=p.read_bytes()
def tree(p):
 for f in Path(p).rglob('*'):
  if f.is_file() and '__pycache__' not in f.parts:add(f)
for name in ['coupled.py','study_v3.py','nonlinear_study.py','energy_verify.py']:add(ROOT/'work/research_v3'/name)
tree(ROOT/'work/research_v3/results')
add(ROOT/'work/research_v3/cad/parameters.json')
add(ROOT/'work/research/study.py')
for f in (ROOT/'work/research/results').iterdir():
 if f.is_file() and not f.name.startswith('debug_'):add(f)
for name in ['build.py','content.py','cad_v4.py','check_cad.py','motion_check.py','blender_render.py','contact_render.py','cut_mesh.py','module_render.py','export_modules.py','section_extract.py','charts.py','chart_extra.py','friction_chart.py','friction_model.py','probe_friction.py','friction_boundary.py','plates.scpt']:
 add(R/name)
tree(R/'results');tree(R/'cad')
for name in ['contact.png','cutaway.png','contact.json','cutaway.json','cuts.json','section.json','探头剖切场景.blend','工程与流程图源.key','工程与流程图源.pdf','plate-1.png','plate-2.png','plate-3.png','plate-4.png','plate-5.png','plate-6.png','plate-7.png','build_check.json','final_review.json']:add(R/name)
for _,rows in PAGES:
 for e in rows:
  if e[0]=='image':
   for ext in ['.png','.pdf','.vsz','.svg']:
    if e[1]!='section' or ext!='.svg':add(R/'figures'/(e[1]+ext))
add(ROOT/'work/figure5/native_charts.py')
add(ROOT/'work/optimization/equations.py')
add(ROOT/'work/visual_plan/crossed.py')
add(OUT/'02_研究数据/四组配对工况.csv')
add('/Users/projectuser/Downloads/附件1：创新项目申报表.docx','inputs/申报表模板.docx')
# Make the archived builder portable; original working script keeps its user-supplied input path.
k='work/final40/build.py';files[k]=files[k].replace(b"Path('/Users/projectuser/Downloads/",b"Path('/Users/projectuser/Downloads/")
s=files[k].decode();start="SRC=Path('/Users/projectuser/Downloads/附件1：创新项目申报表.docx')";s=s.replace(start,"SRC=R.parents[1]/'inputs/申报表模板.docx'");files[k]=s.encode()
k='work/visual_plan/crossed.py';s=files[k].decode().replace("OUT=ROOT/'outputs/模型图表规划'","OUT=ROOT/'outputs/02_研究数据'\nOUT.mkdir(parents=True,exist_ok=True)");files[k]=s.encode()
readme='''# 研究源文件与专业图表模型\n\n本包对应40页申报书，数值结果均为设计假设下的计算，尚无样机或飞行实验数据。教师、成员及审批信息未填。\n\n## 目录与软件\n\n- work/research：前期双质量模型、120组筛选及6×96场景数据。\n- work/research_v3：七自由度模型、四接触活动集、共同120场景、不利8边界、96容差场景、能量与独立求解复核。results中保存输入场景、参数、CSV、JSON和NPZ时程。\n- work/visual_plan/crossed.py：2×2力律/突出量配对研究；384行CSV位于outputs/02_研究数据。\n- work/final40：本次576组探头内摩擦研究、正式表格正文、更新V4实体、剖切、渲染、原生图源与检查记录。\n- work/final40/cad：84个具名B-rep实体的STEP总装和分件、8实体探头芯、15实体接触端；Blender场景、BOM及参数。前/侧/俯视SVG来自CAD。\n- work/final40/figures：正文采用的18幅图及相应Veusz原生.vsz、SVG、PDF、PNG。七幅工程示意与图版布局在“工程与流程图源.key”内可编辑；CAD渲染几何在STEP及.blend内编辑。\n\n工具版本：Python 3.12、NumPy 2.5.5、SciPy 1.18.0、CadQuery 2.6.1 / Open CASCADE 7.8、Veusz 4.2.1、Inkscape 1.4.4、Blender 4.5.3、Keynote。软件本体与依赖库不随包重复分发，依赖可安装到工作Python环境。脚本中的research/python_deps路径是可选本地依赖搜索路径。\n\n## 复算和编辑\n\n在解压根目录运行。先保存随附结果，耗时计算会覆盖其所在results文件。\n\n1. python work/research_v3/study_v3.py\n2. python work/research_v3/nonlinear_study.py\n3. python work/research_v3/energy_verify.py\n4. python work/visual_plan/crossed.py\n5. python work/final40/probe_friction.py，再运行friction_boundary.py补足0.30/0.40 N两档和Radau复核。\n6. 图表工程已内嵌数值，可直接在Veusz打开。重新生成时依次运行charts.py、chart_extra.py、friction_chart.py；后两步含最终图修订。Veusz导出SVG，再用Inkscape导出PNG/PDF。配对图工程paired.vsz对应四组CSV。\n7. cad_v4.py生成CAD，再用check_cad.py、motion_check.py检查。Blender场景已含网格，可直接打开；重新渲染脚本依赖cad/meshes.json及cuts.json。plates.scpt以Keynote组合工程图。\n8. build.py使用inputs模板及本包图稿生成DOCX；渲染为PDF需要Word或LibreOffice及宋体/黑体等中文字体。不同字体环境可能重新分页，随附最终PDF为40页版式依据。\n\n## 成熟度与结果边界\n\n线性探头实体已建模；近恒力芯目前为目标力律与凸轮工作节曲线。CamWorkingPitchCurve.step/.dxf仅含曲线，不是可加工凸轮实体。滚子偏置、根切、轴承、回程、摩擦及寿命须在实施阶段完成。\n\nV4修正探头弹簧中径到5.4 mm，线径约0.460 mm，目标刚度保持350 N/m，止挡环单侧名义间隙约0.220 mm。84实体有效性与11个离散姿态跨模块非弹簧件检查通过；不等同于连续扫掠、公差审查、弹簧压并和可加工性验收。几何质量约277.5 g是密度估算，并非实测或全部运动质量。\n\n探头窗口0.8–1.2 N为研究假设。近恒力模型提高本批安装容差的稳定力一致性，但仍有初触峰值。内摩擦0.30/0.40 N时通过83/96、68/96，保留失败记录。不能将指定场景通过率解释为真实可靠性或全球新颖性证明。\n\n参考文献、来源与核验深度见申报书第36–37页及交付记录；未取得全文的条目未用作完整论文验证。\n'''
files['README.md']=readme.encode()
files['requirements.txt']=b'numpy==2.5.5\nscipy==1.18.0\ncadquery==2.6.1\nlxml\npython-docx\npypdf\nPillow\n'
manifest={n:hashlib.sha256(b).hexdigest() for n,b in files.items()};files['SHA256.json']=json.dumps(manifest,ensure_ascii=False,indent=2).encode()
path=OUT/'03_研究源文件/研究数据_图表与模型源文件.zip'
with ZipFile(path,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for n,b in sorted(files.items()):
  info=ZipInfo(n);info.compress_type=ZIP_DEFLATED;info.comment=json.dumps({'owner':'项目团队','sha256':hashlib.sha256(b).hexdigest()},ensure_ascii=False).encode();z.writestr(info,b)
with ZipFile(path) as z:assert z.testzip() is None;assert len(z.namelist())==len(files)
print('SOURCE_PACKAGE',len(files),path.stat().st_size)

from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,shutil,hashlib
R=Path(__file__).resolve().parent;O=R.parents[1]/'outputs';D=O/'07_研究迭代中';B=R/'cam_cartridge_b'
for src,name in [(R/'figures/近恒力探头_B_移除前侧板示意.png','近恒力探头_候选预览.png'),(B/'PreloadedRollerCamProbe_V5_Candidate.step','近恒力探头_候选实体.step'),(B/'scene_assembly.blend','近恒力探头_候选场景.blend'),(B/'motion_check.json','候选九位置检查.json'),(B/'force_from_CAD_normals.json','候选轮廓力传递核对.json')]:shutil.copy2(src,D/name)
for ext in ['.png','.svg','.vsz','.pdf']:
 p=R/'figures'/('摩擦预算与预紧优化'+ext)
 if p.exists():shutil.copy2(p,D/p.name)
for name in ['friction_budget_candidates.csv','friction_budget_summary.json','cam_loss_coefficients.csv']:shutil.copy2(R/name,O/'02_研究数据'/name)
shutil.copy2(R/'预紧与摩擦预算推导.md',O/'04_研究记录/预紧与摩擦预算推导.md')
(D/'阶段说明.md').write_text('''# 研究迭代中：近恒力探头候选B\n\n本目录是研究阶段候选，尚未替换40页申报书或V4总装。当前B版替换了首轮A版预览；A版仍在研究工作区留档。\n\nB版包含33个有效B-rep实体，增加D形轴/孔防转连接、扭簧端部支承及驱动臂、轴向挡圈、穿轴紧固件和螺母。扭簧名义几何已连接两端支承，运动变形与端部柔度仍待核对。固定支架连接处按固定框架理想化，制造工艺和详细装配图尚未发布。螺纹采用常见的简化包络表示。\n\n准静态设计取0.956 N预紧、20 N/m斜率和4 mm行程；该预紧由力窗口0.8–1.2 N、力律误差±10%的最大最小余量条件得到。附加双向误差预算为0.0604 N，需由导向摩擦、轴承损失和回差共同分配，不代表实测精度或动态峰值改善。图中右侧导向阻力0.020 N为说明预算的假设，白线是零余量边界，左下侧为正余量。\n\n工作段最大压力角约24.57°，九个离散位置所检查非弹簧件无体积相交；零位另核查了扭簧与其他零件，未见体积相交。实体工作曲线法向/扭矩平衡重建的目标力律相对差小于4×10⁻⁷，仅验证建模自洽。\n\n扭簧按E=190 GPa、4有效圈的近似关系定线径，条件性线材弯曲应力约1.02 GPa，尚无具体材料许用值、端部刚度或疲劳试验支持，不能称为强度验收通过。\n\n预览由同版CAD在Blender中渲染，隐藏前侧板及对应轴承以显示内部；源场景保留全部零件。外形大于原直径18 mm线性芯，后续必须完成总装接口、空间和质量适配。\n\n摩擦预算图由Veusz原生工程导出，SVG/PDF经Inkscape生成。源包补充位于03_研究源文件/V5_研究迭代源文件.zip，应与上一轮完整源包共同保留。\n''')
# Standalone supplement, retaining workspace-relative paths for reproduction.
files=[]
for p in R.iterdir():
 if p.is_file() and p.suffix in ['.py','.md','.json','.csv'] and not p.name.startswith('ownership'):files.append(p)
for folder in ['cam_cartridge_b','mass_properties']:
 files.extend(p for p in (R/folder).rglob('*') if p.is_file() and p.suffix not in ['.blend1','.pyc'])
files.extend(p for p in (R/'figures').iterdir() if p.is_file() and (p.name.startswith('摩擦预算') or p.name.startswith('近恒力探头_B')))
root=R.parents[1];zpath=O/'03_研究源文件/V5_研究迭代源文件.zip'
with ZipFile(zpath,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(set(files)):
  data=p.read_bytes();info=ZipInfo(str(p.relative_to(root)));info.compress_type=ZIP_DEFLATED;info.comment=json.dumps({'owner':'项目团队','sha256':hashlib.sha256(data).hexdigest()},ensure_ascii=False).encode();z.writestr(info,data)
 z.comment=json.dumps({'owner':'项目团队','scope':'V5研究迭代补充'},ensure_ascii=False).encode()
with ZipFile(zpath) as z:assert z.testzip() is None
p=R/'progress.json';s=json.loads(p.read_text());s['completed']+=['候选B增加D形扭矩连接、扭簧端部/驱动臂、轴向挡圈和穿轴紧固件，共33实体','候选B九位置干涉及零位扭簧干涉检查通过，CAD法向力核对通过','新增预紧与轴承损失联合预算，0.956 N最大最小预紧值经网格核验','Veusz原生双图、CAD同源Blender新预览及V5研究源包已生成'];s['current']=['候选B总装空间与固定框架制造接口核对','有限姿态动力学及质量映射一致性验证','核对相关文献并把确认结果回写40页正文'];s['phase_status']['V5机构与模型']='B版33实体与独立检查完成；总装接口与材料/端部柔度未完成';s['next']=['按实际接口评估候选B适用性，保留线性基准','冻结输入做新场景配对复核','修订专业图册与40页申报书并复核源包和水印'];p.write_text(json.dumps(s,ensure_ascii=False,indent=2))
print('B版阶段文件与源包已更新')

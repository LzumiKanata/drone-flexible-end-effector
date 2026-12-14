from pathlib import Path
from shutil import copy2
import sys,json
W=Path(__file__).resolve().parent
ROOT=W.parents[1]
S=W.parent/'chapters24'
previous=W.parent/'chapters24_review'
stamp='2与4_装配视角与图表优化版_2026-12-13'
if '--publish' not in sys.argv:
    revised=json.loads((W/'art'/'索引.json').read_text())
    before=json.loads((previous/'art'/'索引.json').read_text())
    assert {'2-2','2-3','2-5','4-3','4-4','4-7'}<=set(revised)
    for n in before.keys()-revised.keys():
        for rel in (f'{n}.svg',f'pdf/{n}.pdf',f'png/{n}.png'):
            copy2(previous/'art'/rel,W/'art'/rel)
    before.update(revised)
    (W/'art'/'索引.json').write_text(json.dumps(dict(sorted(before.items())),ensure_ascii=False,indent=2))
source=(S/'finish.py').read_text()
source=source.replace('2与4_独立重绘版_2026-12-13',stamp)
source=source.replace('2_研究内容_重新配图版','2_研究内容_装配视角修订版').replace('4_技术路线_重新配图版','4_技术路线_装配视角修订版')
source=source.replace("    if n==2:\n        model=ART/'2-2_三独立支足概念组件.step'\n        copy2(model,local/model.name)\n",'')
source=source.replace("    copy2(WORK/'plates.py',local/'plates.py')\n    copy2(WORK/'new_topology_projection.json',local/'new_topology_projection.json')",'')
exec(compile(source,__file__,'exec'))
if '--publish' in sys.argv:
    copy2(W/'拟建双导轨进给台.step',OUT/'4/图源/4-7_拟建双导轨进给台.step')
    copy2(ROOT/'outputs/06_三维与二维模型/BridgePassiveContact_V4.step',OUT/'BridgePassiveContact_V4_同源参考.step')
    (OUT/'六处批注处理.md').write_text('''# 六处批注处理

- 图 2-2 增加从接触侧直接观察的 V4 局部轴测与沿探头轴线的端视。保留 X500 V2 官方机架与 V4 装机关系。
- 图 2-3 重新组织压缩、离壁和载荷分流，并放大 V4 法向弹簧的实际 CAD 簧圈。
- 图 2-5 统一以第 i 个桨盘中心定义三向壁距，区分气动模型、接触反馈、目标合成与执行。控制状态按正文表述，阈值由后续试验确定。
- 图 4-3 加入 V4 导杆、压簧和上下弹簧座的装配分解，同时给出工作剖面及探头芯对照。左图沿轴线移开原实体以展示装配顺序。
- 图 4-4 把接触点、标记和基座坐标系放在独立空间，校准与数据汇聚单列，退出判断与分配路径保持清晰。
- 图 4-7 在 V4 侧投影基础上加入双导轨滑台、驱动传动与测力安装面。新增进给端 STEP 表达拟建台架方案。

V4 现有三足共用足环，中心探头独立伸缩。三支足独立伸缩属于正文后续研究构型。正文段落、原式与版式保留，插图页为 A4 横版。
''',encoding='utf-8')

from pathlib import Path
from shutil import copy2
import sys,json
W=Path(__file__).resolve().parent
ROOT=W.parents[1]
BASE=W.parent/'chapters24'
previous=W.parent/'chapter2_view'
stamp='2与4_接触机理与台架连接修订版_2026-12-13'
if '--publish' not in sys.argv:
    revised=json.loads((W/'art'/'索引.json').read_text())
    original=json.loads((previous/'art'/'索引.json').read_text())
    assert {'2-2','2-3','2-5','4-3','4-7'}<=set(revised)
    for n in original.keys()-revised.keys():
        for rel in (f'{n}.svg',f'pdf/{n}.pdf',f'png/{n}.png'):
            copy2(previous/'art'/rel,W/'art'/rel)
    original.update(revised)
    (W/'art'/'索引.json').write_text(json.dumps(dict(sorted(original.items())),ensure_ascii=False,indent=2))
source=(BASE/'finish.py').read_text()
source=source.replace('2与4_独立重绘版_2026-12-13',stamp)
source=source.replace('2_研究内容_重新配图版','2_研究内容_接触机理修订版').replace('4_技术路线_重新配图版','4_技术路线_台架连接修订版')
source=source.replace("    if n==2:\n        model=ART/'2-2_三独立支足概念组件.step'\n        copy2(model,local/model.name)\n",'')
source=source.replace("    copy2(WORK/'plates.py',local/'plates.py')\n    copy2(WORK/'new_topology_projection.json',local/'new_topology_projection.json')",'')
exec(compile(source,__file__,'exec'))
if '--publish' in sys.argv:
    for f in ('V4_对中台架装配方案.step','台架接口核对.json'):
        copy2(W/f,OUT/'4/图源'/f)
    (OUT/'批注修订与验证.md').write_text('''# 批注修订与验证

- 图 2-2 从 X500 V2 的另一侧重新投影整机，与 V4 接触端轴测和端视并列。采用厂商发布机架几何和同一套项目安装变换，图中桨叶为规格示意。
- 图 2-3 在四个支路内同时画出簧圈、弹簧座、阻尼支路、探头和同一曲面上的接触。以向局部切线布置的接触垫、局部法向反力及离壁间隙对照接触状态。三个独立伸缩支足属于待研构型。
- 图 2-5 用竖直剖面定义桨盘中心至地面与顶棚的距离，用俯视图定义至侧壁的距离，并明示气动修正、姿态与接触反馈、约束分配和异常状态。
- 图 4-3 展开导杆和弹簧座装配，并标出 V4 的名义安装长、中径、线径、探头突出量和回缩行程。
- 图 4-7 新建双导轨滑台、带筋立板、串联测力元件包络、V4 对中法兰和可调壁板。总力通道沿单一串联路径布置，加劲筋均落在测力元件上游。与 V4 接合面贴合，四孔和中心导杆通孔已完成 CAD 几何核对。传感器选型、紧固方式、刚度和动态稳定性待样机验证。
''',encoding='utf-8')

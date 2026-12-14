from pathlib import Path
import sys
import json
from shutil import copy2
import hashlib
from pypdf import PdfReader

W=Path(__file__).resolve().parent
BASE=W.parent/'chapters24'
REV={'2-2','2-3','2-5','4-3','4-4','4-7'}
if '--publish' not in sys.argv:
    updated=json.loads((W/'art/索引.json').read_text())
    before=json.loads((BASE/'art/索引.json').read_text())
    assert updated.keys()==REV
    for num in before.keys()-REV:
        for rel in (f'{num}.svg',f'pdf/{num}.pdf',f'png/{num}.png'):
            copy2(BASE/'art'/rel,W/'art'/rel)
    before.update(updated)
    (W/'art/索引.json').write_text(json.dumps(dict(sorted(before.items())),ensure_ascii=False,indent=2))
# Apply the audited landscape layout and original-paragraph verification to this isolated release.
source=(BASE/'finish.py').read_text()
source=source.replace('2与4_独立重绘版_2026-12-13','2与4_CAD同源批注修订版_2026-12-13')
source=source.replace('2_研究内容_重新配图版','2_研究内容_CAD同源修订版').replace('4_技术路线_重新配图版','4_技术路线_CAD同源修订版')
source=source.replace("    if n==2:\n        model=ART/'2-2_三独立支足概念组件.step'\n        copy2(model,local/model.name)\n",'')
source=source.replace("    copy2(WORK/'plates.py',local/'plates.py')\n    copy2(WORK/'new_topology_projection.json',local/'new_topology_projection.json')",'')
exec(compile(source,__file__,'exec'))
if '--publish' in sys.argv:
    model=ROOT/'outputs/06_三维与二维模型/BridgePassiveContact_V4.step'
    copy2(model,OUT/'BridgePassiveContact_V4_同源参考.step')
    refs={
        '配色与机架依据':ROOT/'outputs/申报表V2_流程详图版_2026-12-12/创新项目申报表_V2_流程详图版.docx',
        '机架装机STEP':ROOT/'outputs/申报表V2_流程详图版_2026-12-12/图表源文件/整机方案/X500V2与V4装机参考.step',
        'V4末端STEP':model
    }
    def checksum(f):
        h=hashlib.sha256()
        with f.open('rb') as fd:
            while buf:=fd.read(2<<20):
                h.update(buf)
        return h.hexdigest()
    ledger={k:{'file':v.name,'sha256':checksum(v)} for k,v in refs.items()}
    (OUT/'模型来源校验.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2))
    (OUT/'批注修改说明.md').write_text('''# 批注修改说明

《2》更新图 2-2、2-3、2-5。图 2-2 使用大 Word 里的 X500 V2 装机模型和同版 V4 末端。图 2-3 按几何间隙、压缩和离壁重画接触关系。图 2-5 区分多壁距离、气动前馈与接触反馈。

《4》更新图 4-3、4-4、4-7。图 4-3 分别用轴向局部剖面表达 V4 法向导杆和中心探头芯，两组弹簧截面取自实体。图 4-4 重画四个测量点及坐标汇聚。图 4-7 保留 V4 末端投影，台架、进给台和测力布置为拟建方案。

正文的三支足独立伸缩属于后续研究构型。现有 V4 采用足环三足与独立中心探头，两套结构在这一点上有区别。Word 保留原文，图注标明采用的模型。

同源 CAD 校验摘要见《模型来源校验.json》。
''',encoding='utf-8')

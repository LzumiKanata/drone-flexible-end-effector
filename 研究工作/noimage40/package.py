from pathlib import Path
from shutil import copy2, copytree
from hashlib import sha256
import csv
import re
from docx import Document
from docx.text.paragraph import Paragraph
from pypdf import PdfReader
import expand

base=expand.ROOT/'outputs/无图片版_图表整合与格式校订_2026-12-13'
dest=expand.DEST
assets=dest/'图源与仿真数据'
data=expand.SUM/'数据与原图档案'
with (expand.SUM/'来源与校验清单.csv').open(newline='') as src:
    rd=csv.reader(src)
    header=next(rd)
    rows=[r for r in rd if r[0] in {'5','6','7','11','20'}]
with (assets/'补充数值图来源与校验.csv').open('w',newline='') as out:
    wr=csv.writer(out)
    wr.writerow(header+['申报书图号'])
    for r in rows:
        img_index={'5':8,'6':9,'7':10,'11':11,'20':12}[r[0]]
        src=expand.SUM/r[1]
        assert sha256(src.read_bytes()).hexdigest()==r[2],src
        target=assets/f'图4-{img_index}_计算档案'/src.name
        target.parent.mkdir(exist_ok=True)
        copy2(src,target)
        wr.writerow([*r[:1],str(target.relative_to(assets)),*r[2:],f'图4-{img_index}'])

audit=(base/'原稿不足与定稿核查.md').read_text()
audit=audit.replace('以学院核定的申报名单和人数口径统一填写。整合稿保留了原人员栏和分工。','团队实际为 8 人，本稿保留原名单及分工。请以学院核定的申报表版本和人数口径确认提交形式。')
audit=audit.replace('本次收到的底稿中，这些表格字段为空。','本次收到的底稿中，这些表格字段为空；整合稿沿用。')
audit=audit.replace('按正文顺序附正式书目与 DOI 或网址。示例照片补原始文件页链接。','1.1 已补四篇代表性论文和 DOI。其余原文人名、器件和示例照片仍需补齐来源。')
audit=audit.replace('整合稿只引用两批可追溯的前期机械数值。','整合稿引用可追溯的前期机械数值和 CAD 派生数据，并在图旁说明适用条件、台架复核步骤和飞行验证边界。')
audit+='''

## 40 页整合版核查

- PDF 共 40 页。正文内整合 25 个图片对象，新增 6 张可编辑表格。图 4-8 至图 4-12 补充刚度边界、重力映射、装配容差、凸轮惯量及共同工况分布。相应数据和校验索引在“图源与仿真数据”文件夹。
- 原章节顺序及 25 组公式内容沿用底稿。公式对象仍使用原兼容格式，原文公式建议以图文版式和物理量定义复核。
- 技术正文统一字体及标题大纲层级，调整手动分页附近的图文组合。前置信息表拆分为功能区，恢复表格网格。原表只有 1 个主持人栏和 4 个成员栏；成员分工正文沿用 8 人叙述，表格栏位保留待学院确认。签字与盖章栏留写空间。
- 第 1.1 节新增桥底接触、近壁气动、全驱动交互及超声检测的文献对照，逐项落实到本项目的验证对象。
- 组会和打印按 PDF 版式。Word 文件保持可编辑，替换字体、打印机或页面设置可使 Word 重新分页。
'''
(dest/'原稿不足与定稿核查.md').write_text(audit)
d=Document(dest/f'{expand.TITLE}.docx')
texts=[Paragraph(p,d._body).text for p in d._element.body.xpath('.//w:p')]
assert any('本项目团队共8名成员' in text for text in texts)
assert len(d.inline_shapes)==25
assert d.core_properties.keywords==expand.OWNER
pdf=PdfReader(dest/f'{expand.TITLE}.pdf')
assert len(pdf.pages)==40
assert pdf.metadata.get('/Ownership')==expand.OWNER
assert any('本项目团队共8' in re.sub(r'\s+','',pg.extract_text()) for pg in pdf.pages)
print('审核通过：40 页、图像对象 25 个、项目组 8 人、所有权标记及图源哈希校验。')

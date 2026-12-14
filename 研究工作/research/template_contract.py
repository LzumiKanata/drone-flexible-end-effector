from pathlib import Path
from docx import Document
from lxml import etree as E
from zipfile import ZipFile
import hashlib,json
p=Path('/Users/projectuser/Downloads/附件1：创新项目申报表.docx');d=Document(p);s=d.sections[0]
n={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
e=[]
for ti,t in enumerate(d.tables):
 for ri,r in enumerate(t.rows):
  e.append({'table':ti,'row':ri,'height_emu':r.height,'height_rule':str(r.height_rule),'cells':len(r._tr.tc_lst),'tcPr':[E.tostring(c.tcPr,encoding='unicode') if c.tcPr is not None else '' for c in r._tr.tc_lst]})
Path('work/research/template_measurements.json').write_text(json.dumps(e,ensure_ascii=False,indent=2))
t=f'''# 申报表执行规格\n原模板：{p}\nSHA-256：{hashlib.sha256(p.read_bytes()).hexdigest()}\n原模板渲染7页、1节；证据见template_render、template_measurements.json、template_style.json及template_package.json。\n\n## 保留规格\nA4纵向，页面EMU {s.page_width}×{s.page_height}；左右页边距{s.left_margin}/{s.right_margin}，上下{s.top_margin}/{s.bottom_margin}；单栏。原封面校徽、标题、制表单位、填写说明、2个主体表格的网格、合并、边框、各栏目与顺序保留。封面16pt，正文12pt宋体，西文Times New Roman；正文首行2字，普通段落为模板原段落克隆。封面项目名较长允许原单元格自动增高，不缩小字号。\n\n## 编辑槽位\nword/document.xml 的w:body/w:tbl[1]（封面）：仅项目名、学科、项目类型标记和申报日期可填；人员、学院、排序、意见留空。\n第二个顶层表：rows0、1、2、5的值格分别填项目名/关键词/学科/200字内简介；来源未证实留空；row4保留2027年1月—2028年4月；rows6—17和rows24—26人员与意见全部保留。\nrow18申请理由保留标题，写与项目相关的已有文件基础；不编造个人履历。row19保留导师课题表及留白。\nrow20项目方案用原正文段落模式填六个子项：背景、目标内容、创新特色、路线、进度、分工；分工按用户要求留白。本槽位是允许扩页的主内容区，可加原字号段落、原生公式与居中插图。row21资源、row22成果、row23经费在原合并格内填充，引用与研究结果在row20内部呈现。\n\n## 图表与分页\n图按原可用宽度不超过146mm，矢量PDF/SVG另交源，DOCX内嵌高分辨率PNG，图注12pt宋体。新增数据表放原大格内，黑白细线、同一正文字号；不另加封面、目录或论文式摘要。长方案行允许跨页，内部图和图注保持同页；意见行不拆分。\n\n## 包保留与验证\n采用复制原包并局部修补，最终只允许document.xml、document.xml.rels、[Content_Types].xml及新增media变化；其余部件按template_package.json逐字节保留。页面与节属性不变。最终渲染逐页检查，人员信息留空、200字以内简介、金额合计、日期和图文参数一致均程序核查。模板源SHA保持不变。\n'''
Path('work/research/artifact.md').write_text(t)
print('模板规格与槽位映射已保存。')

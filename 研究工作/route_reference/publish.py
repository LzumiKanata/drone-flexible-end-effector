from pathlib import Path
from pypdf import PdfReader,PdfWriter
here=Path(__file__).resolve().parent
raw_path=next((here/'render').glob('*.pdf'))
folder=here.parents[1]/'outputs/申报书_总体路线参考样式版_2026-12-13'
raw=PdfReader(raw_path)
assert len(raw.pages)==40
assert '4.1 总体实现路线' in raw.pages[21].extract_text()
assert all(p.extract_text().strip() for p in raw.pages)
out=PdfWriter(clone_from=raw)
out.add_metadata({'/Title':raw_path.stem,'/Ownership':'项目团队'})
for label,s in [('总体实现路线','4.1 总体实现路线'),('末端设计路线','4.2 多模块自适应柔顺末端设计技术路线'),
                ('台架验证','核心台架对照试验因素'),('签批页','专家组签名')]:
    out.add_outline_item(label,next(i for i,p in enumerate(raw.pages) if s in p.extract_text()))
out.write(folder/raw_path.name)

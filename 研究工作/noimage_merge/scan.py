from docx import Document
from pathlib import Path
import collections
p=Path('/Users/projectuser/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_effthor05von22_4a32/temp/RWTemp/2026-12/5a66f164a47dfb5dff3313a6caf69fa2/无图片版.docx')
d=Document(p)
w=Path(__file__).parent
(w/'text.txt').write_text('\n'.join(f'{i:03} {x.style.name} {x.text}' for i,x in enumerate(d.paragraphs)),encoding='utf-8')
print('paras',len(d.paragraphs),'tables',len(d.tables),'shapes',len(d.inline_shapes),'sections',len(d.sections))
for j,t in enumerate(d.tables):
 print(j,len(t.rows),[c.text[:35] for c in t.rows[0].cells])
for s in d.sections:
 print(s.page_width,s.page_height,s.top_margin,s.left_margin)
print(collections.Counter((r.font.name, r.font.size.pt if r.font.size else None) for p in d.paragraphs for r in p.runs))

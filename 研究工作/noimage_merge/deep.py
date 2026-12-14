from zipfile import ZipFile
from lxml import etree as E
from pathlib import Path
from collections import Counter
import re
p=Path('/Users/projectuser/Library/Containers/com.tencent.xinWeChat/Data/Documents/xwechat_files/wxid_effthor05von22_4a32/temp/RWTemp/2026-12/5a66f164a47dfb5dff3313a6caf69fa2/无图片版.docx')
n={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
with ZipFile(p) as z:
 d=E.fromstring(z.read('word/document.xml'))
 rr={r.get('Id'):r.get('Target') for r in E.fromstring(z.read('word/_rels/document.xml.rels'))}
 ps=d.xpath('//w:body//w:p',namespaces=n)
 tx=lambda q:''.join(q.xpath('.//w:t/text() | .//m:t/text()',namespaces=n))
 lines=[]
 for i,q in enumerate(ps):
  bits=[rr[x] for x in q.xpath('.//a:blip/@r:embed',namespaces=n)]
  t=tx(q)
  lines.append(f'{i:03} {t} '+('['+','.join(bits)+']' if bits else ''))
 Path('work/noimage_merge/deep.txt').write_text('\n'.join(lines))
 print('段落',len(ps),'表格',len(d.xpath('//w:tbl',namespaces=n)),'公式',len(d.xpath('//m:oMath',namespaces=n)))
 print('主要字体',Counter(tuple(sorted([(k.split('}')[-1],v) for k,v in r.attrib.items()])) for r in d.xpath('//w:rFonts',namespaces=n)).most_common(12))
 print('标题层级',d.xpath('//w:outlineLvl/@w:val',namespaces=n))
 for x in lines:
  if re.search(r'^\d+ (([0-9]+\.){1,3}\d*|[一二三四五六七八九十]、|图|表|参考文献|\[media/)',x):print(x[:180])

from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
import json,posixpath,hashlib
from docx import Document

R=Path(__file__).resolve().parent
P=R.parent.parent/'outputs/创新项目申报表_原创研究与模型优化版.docx'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
REL='http://schemas.openxmlformats.org/package/2006/relationships'
DR='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'w':W}
checks=[]
with ZipFile(P) as z:
 assert z.testzip() is None
 for name in z.namelist():
  if name.endswith('.xml') or name.endswith('.rels'):E.fromstring(z.read(name))
  if not name.endswith('.rels'):continue
  # OPC: foo/_rels/bar.xml.rels belongs to foo/bar.xml, not foo/.
  source=posixpath.join(posixpath.dirname(posixpath.dirname(name)),posixpath.basename(name)[:-5]) if name!='_rels/.rels' else ''
  for rel in E.fromstring(z.read(name)):
   if rel.get('TargetMode')=='External':continue
   target=posixpath.normpath(posixpath.join(posixpath.dirname(source),rel.get('Target'))).lstrip('/')
   assert target in z.namelist(),(name,target)
 rels={r.get('Id'):r.get('Target') for r in E.fromstring(z.read('word/_rels/document.xml.rels'))}
 x=E.fromstring(z.read('word/document.xml'))
 for el in x.iter():
  for attr in ['embed','id','link']:
   rid=el.get('{'+DR+'}'+attr)
   if rid:assert rid in rels,rid
 images=[n for n in z.namelist() if n.startswith('word/media/') and not n.endswith('/')]
 assert all(len(z.read(n))>0 for n in images)
 assert sum(1 for n in images if '/bridge_' in n)==7
 main=x.find('w:body',N).findall('w:tbl',N)[1]
 assert len(main.findall('w:tr',N))==27
 Document(P)
report=dict(ok=True,sha256=hashlib.sha256(P.read_bytes()).hexdigest(),xml_parsed=True,relationships_resolve=True,all_media_nonempty=True,new_images=7,original_main_rows=27,python_docx_opens=True,native_equations=len(x.findall('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath')),note='Validation is package consistency, not full schema validation. Original directory entries are retained; they are not images.')
(R/'application_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(json.dumps(report,ensure_ascii=False))

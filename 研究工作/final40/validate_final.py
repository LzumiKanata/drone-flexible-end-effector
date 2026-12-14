from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from pypdf import PdfReader
import json,csv,hashlib,collections,posixpath
R=Path(__file__).resolve().parent;O=R.parents[1]/'outputs';src=Path('/Users/projectuser/Downloads/附件1：创新项目申报表.docx')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='01ec643f070fb659e0fdae226fd29b756739c5a60b7e404bdc0058dab5985763'
pdf=PdfReader(O/'01_申报书/创新项目申报书_40页完整版.pdf');assert len(pdf.pages)==40
with ZipFile(O/'01_申报书/创新项目申报书_40页完整版.docx') as z:
 assert z.testzip() is None
 xml=E.fromstring(z.read('word/document.xml'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
 texts=''.join(xml.xpath('//w:t/text()',namespaces=ns));assert '国家级大创' not in texts
 media=[n for n in z.namelist() if n.startswith('word/media/bridge_')];assert len(media)==18
 for n in z.namelist():
  if n.endswith('.rels'):
   root=E.fromstring(z.read(n));base=posixpath.dirname(n).replace('/_rels','')
   for r in root:
    if r.get('TargetMode')=='External':continue
    target=r.get('Target');target=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join(base,target))
    if n=='_rels/.rels':target=r.get('Target').lstrip('/')
    assert target in z.namelist(),(n,target)
 math=len(xml.xpath('//m:oMath',namespaces=ns));assert math>15
rows=list(csv.DictReader((R/'results/probe_friction.csv').open()));assert len(rows)==576
print('friction keys',rows[0].keys())
by=collections.Counter(float(r['friction_N']) for r in rows)
assert by=={0.:96,.05:96,.1:96,.2:96,.3:96,.4:96}
assert sum(r['success']=='True' for r in rows if float(r['friction_N'])==.3)==83
assert sum(r['success']=='True' for r in rows if float(r['friction_N'])==.4)==68
assert len(PdfReader(O/'05_新版图稿/申报书18幅图_高清图册.pdf').pages)==18
with ZipFile(O/'03_研究源文件/研究数据_图表与模型源文件.zip') as z:
 assert z.testzip() is None
 for n,sha in json.loads(z.read('SHA256.json')).items():assert hashlib.sha256(z.read(n)).hexdigest()==sha,n
 assert all(json.loads(i.comment)['owner']=='项目团队' for i in z.infolist())
assert not any(x['overlaps'] for x in json.loads((R/'cad/motion_checks.json').read_text()))
print(json.dumps({'pages':40,'figures':len(media),'native_math':math,'body_characters':len(texts),'friction_rows':len(rows),'source_template_unchanged':True,'source_zip_valid':True,'graph_book_pages':18},ensure_ascii=False))

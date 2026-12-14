from pathlib import Path
from zipfile import ZipFile
from pypdf import PdfReader
import json,subprocess,hashlib
R=Path(__file__).resolve().parent;OUT=R.parents[1]/'outputs';records=json.loads((R/'ownership_manifest.json').read_text());assert len(records)==75
for rec in records:
 p=OUT/rec['path'];assert rec['owner']=='项目团队';assert hashlib.sha256(p.read_bytes()).hexdigest()==rec['marked_sha256']
 mark=json.loads(bytes.fromhex(subprocess.check_output(['/usr/bin/xattr','-px','com.project.ownership',str(p)]).decode()));assert mark['owner']=='项目团队'
 before=R/'ownership_before'/rec['path'];ext=p.suffix.lower()
 if ext=='.pdf':
  a,b=PdfReader(before),PdfReader(p);assert len(a.pages)==len(b.pages);assert b.metadata['/Ownership']=='项目团队'
  assert [x.get_contents().get_data() if x.get_contents() else b'' for x in a.pages]==[x.get_contents().get_data() if x.get_contents() else b'' for x in b.pages]
 if ext=='.docx':
  with ZipFile(before) as a,ZipFile(p) as b:assert a.read('word/document.xml')==b.read('word/document.xml');assert '项目团队' in b.read('docProps/custom.xml').decode()
 if ext=='.csv':assert before.read_bytes()==p.read_bytes()
 if ext=='.zip':
  with ZipFile(before) as a,ZipFile(p) as b:
   assert [(x.filename,x.CRC,x.file_size) for x in a.infolist()]==[(x.filename,x.CRC,x.file_size) for x in b.infolist()]
   assert all(json.loads(i.comment)['owner']=='项目团队' for i in b.infolist())
print('75个交付文件已核验“项目团队”；PDF内容流、Word正文和CSV数据未改变；申报书页数',len(PdfReader(OUT/'01_申报书/创新项目申报书_40页完整版.pdf').pages))
p=R/'progress.json';s=json.loads(p.read_text());s['ownership_text']='项目团队';s['ownership_status']='75个交付文件已改标并核验，正文、数值、页数未变';s['completed']+=['CAD 57刚体质心/惯量和局部质量矩阵提取，24组直接动能核对通过','75个交付文件归属标记更新为项目团队'];s['current']=['12场景×3配置配对先导计算（惯性分配与预紧力律）','预紧力律自由平衡和滚子可装配结构','最接近文献特征核对'];s['pilot_session']=40014;p.write_text(json.dumps(s,ensure_ascii=False,indent=2))

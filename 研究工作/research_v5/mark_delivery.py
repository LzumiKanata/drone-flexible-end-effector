from pathlib import Path
import json,hashlib,csv,io,os,subprocess,base64,uuid
ROOT=Path.cwd();BASE=ROOT/'outputs';R=ROOT/'work/research_v5'
# Reuse tested metadata writers, never the old restore/overwrite loop.
ns={};source=(ROOT/'work/ownership/mark.py').read_text();exec(source.split('records=[]')[0],ns);ns['OWNER']='项目团队'
prior=R/'ownership_manifest.json'
old=json.loads(prior.read_text()) if prior.exists() else []
old={r['path']:r for r in old}
# List paths without hash/size self-reference.
with (BASE/'文件清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['文件','类型'])
 for p in sorted(BASE.rglob('*')):
  if p.is_file() and p.name!='.DS_Store':w.writerow([str(p.relative_to(BASE)),p.suffix.lower().lstrip('.')])
records=[]
for p in sorted(BASE.rglob('*')):
 if not p.is_file() or p.name=='.DS_Store':continue
 rel=str(p.relative_to(BASE));raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest()
 if rel in old and old[rel]['marked_sha256']==sha:
  record=json.dumps({k:old[rel][k] for k in ['owner','mark_id','original_sha256']},ensure_ascii=False,separators=(',',':')).encode()
  subprocess.run(['/usr/bin/xattr','-wx','com.project.ownership',record.hex(),str(p)],check=True)
  records.append(old[rel]);continue
 backup=R/'ownership_before'/rel;backup.parent.mkdir(parents=True,exist_ok=True)
 if not backup.exists():backup.write_bytes(raw)
 mark=ns['payload'](raw);record=json.dumps(mark,ensure_ascii=False,separators=(',',':')).encode();ext=p.suffix.lower();new=raw;method='扩展属性'
 if ext=='.pdf':new=ns['pdf'](raw,mark);method='PDF元数据'
 elif ext=='.png':new=ns['png'](raw,record);method='PNG iTXt元数据'
 elif ext=='.docx':new=ns['docx'](raw,mark,record);method='Word自定义属性'
 elif ext in ['.zip','.key','.numbers']:
  new=ns['archive'](raw,record);method='ZIP包注释'
  if ext=='.zip':
   from zipfile import ZipFile
   stream=io.BytesIO(new)
   with ZipFile(stream,'a') as z:
    for info in z.infolist():
     try:entrymark=json.loads(info.comment)
     except Exception:entrymark={}
     entrymark['owner']='项目团队';info.comment=json.dumps(entrymark,ensure_ascii=False,separators=(',',':')).encode()
    z.comment=record
   new=stream.getvalue()
   with ZipFile(io.BytesIO(new)) as z:assert z.testzip() is None;assert all(json.loads(i.comment)['owner']=='项目团队' for i in z.infolist())
 elif ext=='.svg':
  E=ns['ET'];x=E.fromstring(raw,E.XMLParser(resolve_entities=False,no_network=True));m=E.SubElement(x,'{http://www.w3.org/2000/svg}metadata');E.SubElement(m,'{urn:ownership:project}record').text=record.decode();new=E.tostring(x,xml_declaration=True,encoding='UTF-8');method='SVG元数据'
 elif ext in ['.md','.vsz']:
  token=base64.b64encode(record).decode();new=raw+(('\n\n') if ext=='.md' else ('\n# ownership:'+token+'\n')).encode();method='非显示注释'
 if new!=raw:p.write_bytes(new)
 subprocess.run(['/usr/bin/xattr','-wx','com.project.ownership',record.hex(),str(p)],check=True)
 assert bytes.fromhex(subprocess.check_output(['/usr/bin/xattr','-px','com.project.ownership',str(p)]).decode())==record
 records.append(dict(path=rel,method=method,**mark,marked_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(R/'ownership_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
print('OWNERSHIP_FILES',len(records),'EMBEDDED',sum(r['method']!='扩展属性' for r in records))

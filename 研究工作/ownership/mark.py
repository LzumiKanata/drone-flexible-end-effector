"""Add non-rendering ownership metadata; preserve research data and document content."""
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET
from pypdf import PdfReader, PdfWriter
import subprocess
import os,io,json,hashlib,uuid,struct,zlib,base64
ROOT=Path.cwd()
BASE=ROOT/'outputs'
LOG=ROOT/'work/ownership'
ATTR='com.project.ownership'
OWNER='项目团队'
def sha(data): return hashlib.sha256(data).hexdigest()
def payload(original):
 return {'owner':OWNER,'mark_id':str(uuid.uuid4()),'original_sha256':sha(original)}
def pdf(data,mark):
 r=PdfReader(io.BytesIO(data))
 if r.get_fields(): raise RuntimeError('PDF contains form fields; review before rewriting')
 w=PdfWriter(clone_from=r)
 w.add_metadata({'/Ownership':OWNER,'/OwnershipMarkID':mark['mark_id'],'/OriginalContentSHA256':mark['original_sha256']})
 out=io.BytesIO();w.write(out)
 new=out.getvalue();q=PdfReader(io.BytesIO(new))
 assert len(r.pages)==len(q.pages)
 assert [p.extract_text() for p in r.pages]==[p.extract_text() for p in q.pages]
 assert [p.get_contents().get_data() if p.get_contents() else b'' for p in r.pages]==[p.get_contents().get_data() if p.get_contents() else b'' for p in q.pages]
 assert q.metadata['/Ownership']==OWNER
 return new
def png(data,record):
 assert data[:8]==b'\x89PNG\r\n\x1a\n'
 pos=8
 while data[pos+4:pos+8]!=b'IEND':
  pos+=12+struct.unpack('>I',data[pos:pos+4])[0]
 value=b'Ownership\0\0\0\0\0'+record
 kind=b'iTXt';chunk=struct.pack('>I',len(value))+kind+value+struct.pack('>I',zlib.crc32(kind+value)&0xffffffff)
 new=data[:pos]+chunk+data[pos:]
 def image_chunks(raw):
  at=8;out=[]
  while at<len(raw):
   n=struct.unpack('>I',raw[at:at+4])[0]
   if raw[at+4:at+8] in [b'IHDR',b'IDAT',b'PLTE',b'tRNS']:out.append(raw[at:at+n+12])
   at+=n+12
  return out
 assert image_chunks(data)==image_chunks(new)
 return new
def docx(data,mark,record):
 CP='http://schemas.openxmlformats.org/officeDocument/2006/custom-properties'
 VT='http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes'
 REL='http://schemas.openxmlformats.org/package/2006/relationships'
 CT='http://schemas.openxmlformats.org/package/2006/content-types'
 with ZipFile(io.BytesIO(data)) as z:
  original={n:z.read(n) for n in z.namelist()};infos=z.infolist()
 parts=dict(original)
 custom=ET.fromstring(parts['docProps/custom.xml']) if 'docProps/custom.xml' in parts else ET.Element('{'+CP+'}Properties',nsmap={None:CP,'vt':VT})
 for prop in list(custom):
  if prop.get('name')=='OwnershipMark':custom.remove(prop)
 pid=max([int(x.get('pid','1')) for x in custom]+[1])+1
 prop=ET.SubElement(custom,'{'+CP+'}property',fmtid='{D5CDD505-2E9C-101B-9397-08002B2CF9AE}',pid=str(pid),name='OwnershipMark')
 ET.SubElement(prop,'{'+VT+'}lpwstr').text=record.decode()
 parts['docProps/custom.xml']=ET.tostring(custom,xml_declaration=True,encoding='UTF-8',standalone=True)
 rel=ET.fromstring(parts['_rels/.rels'])
 if not any(e.get('Type','').endswith('/custom-properties') for e in rel):
  ids={e.get('Id') for e in rel};rid='rIdOwnership'
  assert rid not in ids
  ET.SubElement(rel,'{'+REL+'}Relationship',Id=rid,Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties',Target='docProps/custom.xml')
 parts['_rels/.rels']=ET.tostring(rel,xml_declaration=True,encoding='UTF-8',standalone=True)
 ct=ET.fromstring(parts['[Content_Types].xml'])
 if not any(e.get('PartName')=='/docProps/custom.xml' for e in ct):
  ET.SubElement(ct,'{'+CT+'}Override',PartName='/docProps/custom.xml',ContentType='application/vnd.openxmlformats-officedocument.custom-properties+xml')
 parts['[Content_Types].xml']=ET.tostring(ct,xml_declaration=True,encoding='UTF-8',standalone=True)
 out=io.BytesIO()
 with ZipFile(out,'w') as z:
  for info in infos:z.writestr(info,parts.pop(info.filename))
  for n,b in parts.items():z.writestr(n,b)
 new=out.getvalue()
 with ZipFile(io.BytesIO(new)) as z:
  assert z.testzip() is None
  for n,b in original.items():
   if n not in ['docProps/custom.xml','_rels/.rels','[Content_Types].xml']:assert z.read(n)==b,n
 return new
def archive(data,record):
 stream=io.BytesIO(data)
 with ZipFile(stream,'a') as z:
  old=[(i.filename,i.CRC,i.file_size) for i in z.infolist()]
  z.comment=record
 result=stream.getvalue()
 with ZipFile(io.BytesIO(result)) as z:
  assert z.comment==record
  assert old==[(i.filename,i.CRC,i.file_size) for i in z.infolist()]
  assert z.testzip() is None
 return result
records=[]
paths=sorted(p for p in BASE.rglob('*') if p.is_file())
for path in paths:
 backup=LOG/'before'/path.relative_to(BASE)
 original=backup.read_bytes() if backup.exists() else path.read_bytes();mark=payload(original)
 # Backup supports lossless rollback, outside the delivery directory.
 backup=LOG/'before'/path.relative_to(BASE)
 backup.parent.mkdir(parents=True,exist_ok=True)
 if not backup.exists():backup.write_bytes(original)
 record=json.dumps(mark,ensure_ascii=False,separators=(',',':')).encode()
 ext=path.suffix.lower();new=original;method='扩展属性'
 if ext=='.pdf':new=pdf(original,mark);method='PDF元数据'
 elif ext=='.png':new=png(original,record);method='PNG iTXt元数据'
 elif ext=='.docx':new=docx(original,mark,record);method='Word自定义属性'
 elif ext in ['.zip','.key','.numbers']:new=archive(original,record);method='ZIP包注释'
 elif ext=='.svg':
  parser=ET.XMLParser(resolve_entities=False,no_network=True)
  root=ET.fromstring(original,parser)
  meta=ET.SubElement(root,'{http://www.w3.org/2000/svg}metadata')
  ET.SubElement(meta,'{urn:ownership:project}record').text=record.decode()
  new=ET.tostring(root,xml_declaration=True,encoding='UTF-8');method='SVG metadata'
 elif ext in ['.md','.vsz']:
  token=base64.b64encode(record).decode()
  new=original+(('\n\n') if ext=='.md' else ('\n# ownership:'+token+'\n')).encode();method='非显示注释'
 if new!=original:
  temp=path.with_name(path.name+'.ownership-tmp')
  temp.write_bytes(new);os.chmod(temp,path.stat().st_mode);os.replace(temp,path)
 subprocess.run(['/usr/bin/xattr','-wx',ATTR,record.hex(),str(path)],check=True)
 actual=subprocess.check_output(['/usr/bin/xattr','-px',ATTR,str(path)]).decode()
 assert bytes.fromhex(actual)==record
 if ext=='.csv':assert path.read_bytes()==original
 records.append(dict(path=str(path.relative_to(BASE)),method=method,**mark,marked_sha256=sha(path.read_bytes())))
 print(path.relative_to(BASE),method,flush=True)
(LOG/'manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
print('COUNT',len(records),'EMBEDDED',sum(r['method']!='扩展属性' for r in records))

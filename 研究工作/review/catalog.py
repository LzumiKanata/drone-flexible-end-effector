from pathlib import Path
import zipfile, hashlib, json, collections, xml.etree.ElementTree as ET, difflib

ROOT=Path('/Users/projectuser/Desktop/outputs')
OUT=Path(__file__).parent
records=[]
unique={}

def add(data, source, name):
    digest=hashlib.sha256(data).hexdigest()
    ext=Path(name).suffix.lower()
    blob=OUT/'blobs'/(digest[:16]+ext)
    if digest not in unique:
        blob.write_bytes(data)
        unique[digest]={'hash':digest,'size':len(data),'ext':ext,'blob':str(blob.resolve()),'names':[],'sources':[]}
    unique[digest]['names'].append(name)
    unique[digest]['sources'].append(source)
    records.append({'source':source,'name':name,'hash':digest,'size':len(data),'ext':ext})

for path in sorted(ROOT.rglob('*')):
    if not path.is_file(): continue
    if path.suffix.lower()=='.zip':
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                if info.is_dir(): continue
                add(z.read(info),path.name,info.filename)
    else: add(path.read_bytes(),'目录文件',str(path.relative_to(ROOT)))

W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for item in unique.values():
    p=Path(item['blob'])
    text=''
    if item['ext']=='.docx':
        with zipfile.ZipFile(p) as z:
            for fn in z.namelist():
                if fn=='word/document.xml' or fn.startswith(('word/header','word/footer','word/footnotes','word/endnotes')) and fn.endswith('.xml'):
                    el=ET.fromstring(z.read(fn))
                    lines=[]
                    for paragraph in el.iter(W+'p'):
                        parts=[]
                        for t in paragraph.iter():
                            if t.tag in [W+'t','{http://schemas.openxmlformats.org/officeDocument/2006/math}t']: parts.append(t.text or '')
                            elif t.tag==W+'tab': parts.append('\t')
                            elif t.tag==W+'br': parts.append('\n')
                        s=''.join(parts)
                        if s.strip(): lines.append(s)
                    text+='\n### '+fn+'\n'+'\n'.join(lines)+'\n'
            item['images']=len([x for x in z.namelist() if x.startswith('word/media/')])
    elif item['ext'] in ['.md','.m','.py','.tex','.sty','.json','.txt','.csv','.scad']:
        text=p.read_text(errors='replace')
    if text:
        tp=OUT/'text'/(item['hash'][:16]+'.txt')
        tp.write_text(text)
        item['text_path']=str(tp.resolve())
        item['text_chars']=len(text)

(OUT/'catalog.json').write_text(json.dumps({'records':records,'unique':list(unique.values())},ensure_ascii=False,indent=2))
print('条目数',len(records),'唯一内容数',len(unique),'唯一内容MB',round(sum(v['size'] for v in unique.values())/1e6,2))
print('唯一扩展名',dict(collections.Counter(v['ext'] for v in unique.values())))
for v in unique.values():
    if v['ext'] in ['.docx','.md','.py','.m','.json','.tex','.sty']:
        print(v['hash'][:16],v['ext'],v.get('text_chars',0),' | '.join(dict.fromkeys(v['names'])))

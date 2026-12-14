from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,csv,sys
ROOT=Path.cwd();BASE=ROOT/'outputs';WORK=ROOT/'work/file_cleanup'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
moves=[];deletes=[]
def move(src,dst):
 p=BASE/src
 if p.is_file():moves.append((p,BASE/dst))
for p in BASE.glob('*.docx'):
 if p.name.startswith('创新项目申报表'):
  move(p.name,'01_申报书/申报表_待修订.docx')
 else:
  moves.append((p,WORK/'历史文本'/ '申报书_历史研究稿.docx'))
for p in BASE.glob('*.md'):
 move(p.name,'04_研究记录/'+p.name)
move('全量文件索引.csv','04_研究记录/原始资料索引_历史.csv')
move('原创研究_图表与三维模型源文件.zip','03_研究源文件/前期研究源文件.zip')
for p in (BASE/'机械与研究图版').iterdir():
 if p.suffix in ['.numbers','.csv']:move(str(p.relative_to(BASE)),'02_研究数据/'+p.name)
 elif p.suffix=='.vsz':move(str(p.relative_to(BASE)),'03_研究源文件/历史图表工程/'+p.name)
 elif p.suffix=='.md':move(str(p.relative_to(BASE)),'04_研究记录/'+p.name)
 elif p.suffix=='.zip':
  with ZipFile(p) as z:
   for info in z.infolist():
    q=p.parent/info.filename
    assert q.is_file() and hashlib.sha256(q.read_bytes()).digest()==hashlib.sha256(z.read(info)).digest(),info.filename
  deletes.append((p,'压缩包内文件已逐项核对，保留的工程和数据另行归类'))
 else:deletes.append((p,'已退回的旧数据图及重复导出'))
for p in (BASE/'模型图表规划').iterdir():
 if p.suffix=='.csv':move(str(p.relative_to(BASE)),'02_研究数据/'+p.name)
 elif p.suffix=='.zip':
  with ZipFile(p) as z:
   for info in z.infolist():
    if info.filename=='说明.txt':continue
    q=ROOT/info.filename
    assert q.is_file() and hashlib.sha256(q.read_bytes()).digest()==hashlib.sha256(z.read(info)).digest(),info.filename
  deletes.append((p,'压缩包的研究程序、数据与模型已逐项核对相同源文件，删除附带旧说明'))
 else:deletes.append((p,'已退回的旧规划图及重复导出'))
for p in [BASE/'三维模型_总装与爆炸图.png',BASE/'.DS_Store']:
 if p.is_file():deletes.append((p,'已退回的旧预览图' if p.suffix=='.png' else '目录缓存'))
assert len({p for p,q in moves}|{p for p,q in deletes})==len(moves)+len(deletes)
record={'move':[dict(source=str(p.relative_to(ROOT)),target=str(q.relative_to(ROOT)),sha256=digest(p)) for p,q in moves],
'delete':[dict(path=str(p.relative_to(ROOT)),reason=q,bytes=p.stat().st_size,sha256=digest(p)) for p,q in deletes]}
if '--apply' not in sys.argv:
 (WORK/'cleanup_plan.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
 print('移位',len(moves),'删除',len(deletes),'删除字节',sum(x['bytes'] for x in record['delete']))
 for item in record['move']:print('MOVE',item['source'],'->',item['target'])
 for item in record['delete']:print('DELETE',item['path'],item['reason'])
else:
 expected=json.loads((WORK/'cleanup_plan.json').read_text());assert record==expected,'文件发生变化，请重新预演'
 for p,q in moves:
  assert not q.exists(),q
  q.parent.mkdir(parents=True,exist_ok=True);shutil.move(p,q)
 for p,reason in deletes:p.unlink()
 for folder in ['机械与研究图版','模型图表规划']:
  (BASE/folder).rmdir()
 for item in record['move']:
  assert digest(ROOT/item['target'])==item['sha256']
 (WORK/'cleanup_result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
 print('整理完成；移动文件均经 SHA-256 复核。删除',len(deletes),'个文件，共',sum(x['bytes'] for x in record['delete']),'字节。')

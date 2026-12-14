from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
from copy import deepcopy
import sys,json,hashlib,re
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));sys.path.insert(0,str(R.parent/'optimization'))
from content import TITLE,INTRO,SCHEME,RESOURCES,OUTCOMES,BUDGET
from equations import node,run,seq,sub,sup,frac,v
from docx import Document
from docx.shared import Mm
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math';REL='http://schemas.openxmlformats.org/package/2006/relationships';DR='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'w':W,'m':M};qn=lambda x:'{'+W+'}'+x
SRC=Path('/Users/projectuser/Downloads/附件1：创新项目申报表.docx');OUT=R.parent.parent/'outputs/创新项目申报表_原创研究与模型优化版.docx'
with ZipFile(SRC) as z:parts={n:z.read(n) for n in z.namelist()}
x=E.fromstring(parts['word/document.xml']);tabs=x.find('w:body',N).findall('w:tbl',N);main=tabs[1];rows=main.findall('w:tr',N);cover=tabs[0].findall('w:tr',N)
def tc(r,idx=0):return r.findall('w:tc',N)[idx]
base=deepcopy(tc(rows[20]).findall('w:p',N)[2]);head=deepcopy(tc(rows[20]).findall('w:p',N)[0])
# Named paragraph roles retain the original 12pt Songti/TNR formatting.
def para(s,bold=False,center=False,indent=True,small=False):
 p=deepcopy(head if bold else base)
 for child in list(p):
  if child.tag!=qn('pPr'):p.remove(child)
 pp=p.find('w:pPr',N)
 if pp is None:pp=E.SubElement(p,qn('pPr'))
 for old in pp.findall('w:numPr',N):pp.remove(old)
 for old in pp.findall('w:ind',N):pp.remove(old)
 if indent and not bold and not center:
  ind=E.SubElement(pp,qn('ind'));ind.set(qn('firstLine'),'480');ind.set(qn('firstLineChars'),'200')
 jc=pp.find('w:jc',N)
 if jc is None:jc=E.SubElement(pp,qn('jc'))
 jc.set(qn('val'),'center' if center else 'both')
 sp=pp.find('w:spacing',N)
 if sp is None:sp=E.SubElement(pp,qn('spacing'))
 sp.set(qn('after'),'70');sp.set(qn('line'),'276');sp.set(qn('lineRule'),'auto')
 wc=E.SubElement(pp,qn('widowControl'));wc.set(qn('val'),'1')
 if bold:
  kl=E.SubElement(pp,qn('keepLines'));kl.set(qn('val'),'1')
  kn=E.SubElement(pp,qn('keepNext'));kn.set(qn('val'),'1')
 r=E.SubElement(p,qn('r'));rp=E.SubElement(r,qn('rPr'));f=E.SubElement(rp,qn('rFonts'))
 for a,b in [('ascii','Times New Roman'),('hAnsi','Times New Roman'),('eastAsia','宋体')]:f.set(qn(a),b)
 size=E.SubElement(rp,qn('sz'));size.set(qn('val'),'24')
 if bold:E.SubElement(rp,qn('b'))
 t=E.SubElement(r,qn('t'));t.text=s;t.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 if '_' in s:
  p.remove(r)
  for token in re.split(r'([A-Za-zμ]+_[A-Za-z0-9θ]+)',s):
   if re.fullmatch(r'[A-Za-zμ]+_[A-Za-z0-9θ]+',token):
    a,b=token.split('_');om=node('oMath',v(a,b))
    for sz in om.findall('.//w:sz',N):sz.set(qn('val'),'24')
    p.append(om)
   elif token:
    rr=E.SubElement(p,qn('r'));rr.append(deepcopy(rp));tt=E.SubElement(rr,qn('t'));tt.text=token;tt.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
 return p

def fill_cell(cell,s,keep_first=False):
 ps=cell.findall('w:p',N);p=ps[0];rp=p.find('w:pPr/w:rPr',N);rp=deepcopy(rp) if rp is not None else None
 for child in list(p):
  if child.tag!=qn('pPr'):p.remove(child)
 r=E.SubElement(p,qn('r'))
 if rp is not None:r.append(rp)
 if r.find('w:rPr',N) is None:r.append(deepcopy(para('').find('w:r/w:rPr',N)))
 E.SubElement(r,qn('t')).text=s
 for extra in ps[1:]:cell.remove(extra)
# Only factual/project fields; personnel and recommendation slots remain untouched.
fill_cell(tc(cover[2],1),TITLE)
cr=tc(cover[2],1).find('w:p/w:r',N);cr.find('w:t',N).text=TITLE.split('柔顺')[0];E.SubElement(cr,qn('br'));E.SubElement(cr,qn('t')).text='柔顺'+TITLE.split('柔顺')[1]
fill_cell(tc(cover[4],1),'机械工程')
sp=tabs[0].getnext()
if sp is not None and sp.tag==qn('p') and not sp.xpath('.//w:t|.//w:br',namespaces=N):sp.getparent().remove(sp)
# Start the main form on its own page after the original instructions.
breakp=E.Element(qn('p'));bpr=E.SubElement(breakp,qn('pPr'));spacing=E.SubElement(bpr,qn('spacing'));spacing.set(qn('before'),'0');spacing.set(qn('after'),'0');spacing.set(qn('line'),'20');spacing.set(qn('lineRule'),'exact');br=E.SubElement(E.SubElement(breakp,qn('r')),qn('br'));br.set(qn('type'),'page');main.addprevious(breakp)
# Existing checkbox artwork is retained; add a normal text mark to the relevant line.
ctype=tc(cover[3],1);ctype.findall('w:p',N)[0].append(deepcopy(para('（申报）').find('w:r',N)))
for ri,text in [(0,TITLE),(1,'无人机；桥梁壁面接触检测；被动柔顺；刚度协同；稳定接触'),(2,'机械工程'),(5,INTRO)]:fill_cell(tc(rows[ri],1),text)
assert len(INTRO)<=200,len(INTRO)
# Keep the heading of the application-reason field and explain only verified work.
app=tc(rows[18]);app.append(para('本项目围绕桥梁壁面接触检测的机械适应问题开展研究，已形成参数化结构、接触模型、求解与绘图脚本等前期材料，并在本次申报准备中完成独立的参数筛选与计算复核。申请拟通过系统的机构设计、标定和对照试验，将前期数值研究推进为可测量、可复核的样机与实验成果。'))
# Minimal relationship additions for generated figures.
rels=E.fromstring(parts['word/_rels/document.xml.rels']);imageid=200;picid=200

def image_paragraph(stem):
 global imageid,picid
 path=R/'figures'/(stem+'.png');assert path.exists(),path
 temp=Document();p=temp.add_paragraph();p.add_run().add_picture(str(path),width=Mm(143));pic=deepcopy(p._p)
 rid='rIdBridge'+str(imageid);filename='bridge_'+stem+'.png';imageid+=1
 for blip in pic.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip'):blip.set('{'+DR+'}embed',rid)
 for dp in pic.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'):dp.set('id',str(picid));picid+=1
 pp=E.Element(qn('pPr'));j=E.SubElement(pp,qn('jc'));j.set(qn('val'),'center');kn=E.SubElement(pp,qn('keepNext'));kn.set(qn('val'),'1');pic.insert(0,pp)
 rel=E.SubElement(rels,'{'+REL+'}Relationship');rel.set('Id',rid);rel.set('Type',DR+'/image');rel.set('Target','media/'+filename);parts['word/media/'+filename]=path.read_bytes();return pic

def image_block(stem,caption):
 t=E.Element(qn('tbl'));pr=E.SubElement(t,qn('tblPr'));tw=E.SubElement(pr,qn('tblW'));tw.set(qn('w'),'8200');tw.set(qn('type'),'dxa');bd=E.SubElement(pr,qn('tblBorders'))
 for side in ['top','left','bottom','right','insideH','insideV']:
  b=E.SubElement(bd,qn(side));b.set(qn('val'),'nil')
 grid=E.SubElement(t,qn('tblGrid'));E.SubElement(grid,qn('gridCol')).set(qn('w'),'8200');tr=E.SubElement(t,qn('tr'));trpr=E.SubElement(tr,qn('trPr'));E.SubElement(trpr,qn('cantSplit'));c=E.SubElement(tr,qn('tc'));cp=E.SubElement(c,qn('tcPr'));cw=E.SubElement(cp,qn('tcW'));cw.set(qn('w'),'8200');cw.set(qn('type'),'dxa');marg=E.SubElement(cp,qn('tcMar'))
 for side in ['top','left','bottom','right']:
  mm=E.SubElement(marg,qn(side));mm.set(qn('w'),'0');mm.set(qn('type'),'dxa')
 c.append(image_paragraph(stem));c.append(para(caption,center=True,indent=False));return t

def text_block(paragraphs):
 t=E.Element(qn('tbl'));pr=E.SubElement(t,qn('tblPr'));tw=E.SubElement(pr,qn('tblW'));tw.set(qn('w'),'8300');tw.set(qn('type'),'dxa');bd=E.SubElement(pr,qn('tblBorders'))
 for side in ['top','left','bottom','right','insideH','insideV']:
  b=E.SubElement(bd,qn(side));b.set(qn('val'),'nil')
 grid=E.SubElement(t,qn('tblGrid'));E.SubElement(grid,qn('gridCol')).set(qn('w'),'8300');tr=E.SubElement(t,qn('tr'));tp=E.SubElement(tr,qn('trPr'));E.SubElement(tp,qn('cantSplit'));c=E.SubElement(tr,qn('tc'));cp=E.SubElement(c,qn('tcPr'));cb=E.SubElement(cp,qn('tcBorders'));cm=E.SubElement(cp,qn('tcMar'))
 for side in ['top','left','bottom','right']:
  b=E.SubElement(cb,qn(side));b.set(qn('val'),'nil');m=E.SubElement(cm,qn(side));m.set(qn('w'),'0');m.set(qn('type'),'dxa')
 for p in paragraphs:c.append(p)
 return t

def mathp(lines):
 out=[]
 for line in lines:
  p=para('',center=True,indent=False)
  for r in p.findall('w:r',N):p.remove(r)
  om=node('oMath',*line)
  for sz in om.findall('.//w:sz',N):sz.set(qn('val'),'24')
  p.append(om);out.append(p)
 return out

def formulas(tag):
 if tag=='dynamics':return [['M ',v('z̈','b'),' = u − ',v('F','s'),'； m ',v('z̈','h'),' = ',v('F','s'),' − ',v('F','n')]]
 if tag=='spring':return [[v('F','s'),' = ',v('F','0'),' + ',v('k','n'),'x + ',v('c','n'),'ẋ + ',v('K','e'),' min(x,0)'],[' + ',v('K','e'),' max(x − s,0)']]
 if tag=='static':return [[v('F','n,ss'),' = ',frac(seq(v('F̄','0'),' + ',v('k','n'),'d'),seq('1 + ',frac(v('k','n'),v('K','b')),' + ',frac(v('k','n'),v('K','c'))))],[v('F̄','0'),' = ',frac(seq(v('F','0'),v('K','e')),seq(v('K','e'),' + ',v('k','n')))]]
 if tag=='lateral':return [[frac(seq('D + ',v('F','g')),seq(v('u','max'),'(1 − τ)')),' ≤ ',v('k','t,0'),' ≤ ',frac(seq(v('μ','min'),v('F','min'),' − ',v('F','g')),seq(v('e','max'),'(1 + τ)'))]]
 if tag=='tilt':return [['ψ = ',frac(seq(v('k','θ'),'α + ',v('F','n'),'e + h',v('F','t')),seq(v('k','θ'),' + ',frac(seq('3',v('k','p'),sup('a','2')),'2')))], [v('f','i'),' = ',frac(v('F','n'),'3'),' + ',v('k','p'),v('r','i',True),'ψ ≥ 0']]
 raise ValueError(tag)

def table(data):
 # Source-derived, unshaded black-bordered tables fit inside the original cell.
 t=E.Element(qn('tbl'));pr=E.SubElement(t,qn('tblPr'));w=E.SubElement(pr,qn('tblW'));w.set(qn('w'),'8100');w.set(qn('type'),'dxa');bd=E.SubElement(pr,qn('tblBorders'))
 for n in ['top','left','bottom','right','insideH','insideV']:
  e=E.SubElement(bd,qn(n));e.set(qn('val'),'single');e.set(qn('sz'),'4');e.set(qn('color'),'000000')
 grid=E.SubElement(t,qn('tblGrid'));widths=([1500,1700,1700,1600,1600] if len(data[0])==5 else [1700,1300,5100])
 for width in widths:g=E.SubElement(grid,qn('gridCol'));g.set(qn('w'),str(width))
 for i,row in enumerate(data):
  tr=E.SubElement(t,qn('tr'));trpr=E.SubElement(tr,qn('trPr'));E.SubElement(trpr,qn('cantSplit'))
  if i==0:E.SubElement(trpr,qn('tblHeader'))
  for txt,width in zip(row,widths):
   c=E.SubElement(tr,qn('tc'));cp=E.SubElement(c,qn('tcPr'));cw=E.SubElement(cp,qn('tcW'));cw.set(qn('w'),str(width));cw.set(qn('type'),'dxa');pp=para(txt,bold=i==0,center=False,indent=False);pp.find('w:pPr/w:jc',N).set(qn('val'),'left');c.append(pp)
 return t
s=json.loads((R/'results/summary.json').read_text());res=[['配置','kₙ / N·m⁻¹','cₙ / N·s·m⁻¹','预紧 / N','满足条件数']]
for g in ['R','S','H0','P']:
 r=next(x for x in s['nominal'] if x['group']==g);res.append([g,f"{r['k']:.0f}",f"{r['c']:.0f}",f"{r['preload']:.1f}",f"{s['holdout'][g]['success']}/96"])
cell=tc(rows[20]);savedfirst=deepcopy(cell.find('w:p',N))
for child in list(cell):
 if child.tag!=qn('tcPr'):cell.remove(child)
pending=[savedfirst]
for entry in SCHEME:
 typ=entry[0]
 if typ in ['h','p','ref']:
  subheading=bool(typ=='p' and re.match(r'^\d\.\d ',entry[1]));pp=para(entry[1],bold=typ=='h' or subheading,indent=typ!='ref' and not subheading)
  if typ=='ref':pp.find('w:pPr/w:jc',N).set(qn('val'),'left')
  if typ=='h' or subheading:pending.append(pp)
  elif pending:cell.append(text_block(pending+[pp]));pending=[]
  else:cell.append(pp)
 elif typ=='eq':
  for pp in mathp(formulas(entry[1])):cell.append(pp)
 elif typ=='table':cell.append(table(res));cell.append(para('',indent=False))
 elif typ=='image':cell.append(image_block(entry[1],entry[2]))
if pending:cell.append(text_block(pending));cell.append(para('',indent=False))
# Allow the long source row to expand across pages.
for ri in [18,20,21,22,23]:
 trpr=rows[ri].find('w:trPr',N)
 if trpr is not None:
  for e in trpr.findall('w:cantSplit',N):trpr.remove(e)
for ri,seqp in [(21,RESOURCES),(22,OUTCOMES)]:
 c=tc(rows[ri]);ps=c.findall('w:p',N)
 for p in ps[1:]:c.remove(p)
 for s0 in seqp:c.append(para(s0))
c=tc(rows[23]);ps=c.findall('w:p',N)
for p in ps[1:]:c.remove(p)
c.append(para('拟申请2.00万元，以下为估算预算。设备优先共享或租赁，软件采用开源、免费或学校授权工具；采购前核实报价。'))
c.append(table(BUDGET));c.append(para('经费按设计、样机标定及试验结题分阶段使用，科目与支出按学校规定执行。'))
# These are editable slots; institution and personal fields and all approval rows preserved.
parts['word/document.xml']=E.tostring(x,xml_declaration=True,encoding='UTF-8',standalone=True);parts['word/_rels/document.xml.rels']=E.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone=True)
ct=E.fromstring(parts['[Content_Types].xml']);CT='http://schemas.openxmlformats.org/package/2006/content-types'
if not any(e.get('Extension')=='png' for e in ct):e=E.SubElement(ct,'{'+CT+'}Default');e.set('Extension','png');e.set('ContentType','image/png')
parts['[Content_Types].xml']=E.tostring(ct,xml_declaration=True,encoding='UTF-8',standalone=True)
with ZipFile(OUT,'w',ZIP_DEFLATED) as z:
 for k,b in parts.items():z.writestr(k,b)
with ZipFile(SRC) as z:
 changed=[k for k in z.namelist() if parts[k]!=z.read(k)]
 assert set(changed)<= {'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'},changed
 original=E.fromstring(z.read('word/document.xml'));orows=original.find('w:body',N).findall('w:tbl',N)[1].findall('w:tr',N)
 for ri in list(range(6,18))+[19,24,25,26]:assert E.tostring(rows[ri])==E.tostring(orows[ri]),ri
 assert E.tostring(x.find('w:body/w:sectPr',N))==E.tostring(original.find('w:body/w:sectPr',N))
(R/'application_build_check.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),output_sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(),intro_characters=len(INTRO),changed_existing_parts=changed,new_images=imageid-200,personnel_unchanged=True,geometry_unchanged=True),ensure_ascii=False,indent=2))
print(OUT);print('Intro chars',len(INTRO),'images',imageid-200)

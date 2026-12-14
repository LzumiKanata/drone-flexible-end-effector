from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as E
from copy import deepcopy
import sys,json,hashlib,re
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));sys.path.insert(0,str(R.parent/'optimization'))
from content import TITLE,INTRO,PAGES
import importlib.util
from equations import node,run,seq,sub,sup,frac,v
from docx import Document
from docx.shared import Mm
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';M='http://schemas.openxmlformats.org/officeDocument/2006/math';REL='http://schemas.openxmlformats.org/package/2006/relationships';DR='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
N={'w':W,'m':M};qn=lambda x:'{'+W+'}'+x
SRC=Path('/Users/projectuser/Downloads/附件1：创新项目申报表.docx');OUT=R/'创新项目申报书_40页图文修订版.docx'
with ZipFile(SRC) as z:parts={n:z.read(n) for n in z.namelist()}
x=E.fromstring(parts['word/document.xml']);tabs=x.find('w:body',N).findall('w:tbl',N);main=tabs[1];rows=main.findall('w:tr',N);cover=tabs[0].findall('w:tr',N)
def tc(r,idx=0):return r.findall('w:tc',N)[idx]
base=deepcopy(tc(rows[20]).findall('w:p',N)[2]);head=deepcopy(tc(rows[20]).findall('w:p',N)[0])
# Named paragraph roles retain the original 12pt Songti/TNR formatting.
def para(s,bold=False,center=False,indent=True,small=False,math_inline=True):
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
 if '_' in s and math_inline:
  p.remove(r)
  for token in re.split(r'([A-Za-zμψκρθφ]+_[A-Za-z0-9θ]+)',s):
   if re.fullmatch(r'[A-Za-zμψκρθφ]+_[A-Za-z0-9θ]+',token):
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

# Override layout helpers for the expanded official scheme.
FORM={
'capacity':['N = Σfᵢ + Q','C = μ_f (N − Q) + μ_q Q = μ_f N − (μ_f − μ_q)Q'],
'band':['(D + F_g) / [u_max (1 − τ)] ≤ k_t,0','k_t,0 ≤ [μ_f N_min − (μ_f − μ_q)Q_max − F_g] / [e_max (1 + τ)]'],
'allocation':['k_e = (1/k_q + 1/K_q)⁻¹','Q = k_e (N + 3k_f ℓ) / (3k_f + k_e)'],
'correlated':['ρ = k_e / (3k_f + k_e)','C = [μ_f − (μ_f − μ_q)ρ]N − (μ_f − μ_q)3k_f ρℓ'],
'probe':['δ = (N − k_e ℓ) / (3k_f + k_e)','Q = k_e(δ + ℓ)'],
'active':['δᵢ = z + rᵢ · ψ − gᵢ','fᵢ = kᵢ max(δᵢ,0),   fᵢ ≥ 0'],
'moment':['k_θ(ψ − α) + Σrᵢfᵢ = hF_t','‖M_support‖ ≤ (N − Q)a/2  （任意方向的保守界）'],
'coordinates':['q = [z_b, z, u_x, u_y, ψ_x, ψ_y, z_p]ᵀ','v_t = u̇ + hψ̇'],
'dynamic':['M z̈_b = u − F_s','m_c z̈ = F_s − Σfᵢ − F_q,    m_p z̈_p = F_q − Q'],
'friction':['F_t = −C tanh(‖v_t‖ / v_ε) v_t / ‖v_t‖','F_t · v_t ≤ 0'],
'plateau':['Q_e(r) = 0.98 tanh(r / 0.00025) + 20r','U(r) = 0.98 × 0.00025 ln cosh(r/0.00025) + 10r²'],
'cam':['κ(θ² − θ₀²)/2 = U(r)','θ(r) = [θ₀² + 2U(r)/κ]¹ᐟ²'],
'camkinetic':['T_cam = J_cam[φ′(r)ṙ − ψ̇_x]²/2','M_cam = J_cam b bᵀ,   c_cam = J_cam b φ″(r)ṙ²'],
'preloadbudget':['F₀* = [Q₋ + Q₊ − (1+τ)sL]/2','B* = (1−τ)F₀* − Q₋'],
'coil':['k = Gd⁴ / (8D³n)','c_radial = (D − d)/2 − R_stop','κ ≈ E d⁴ / (64D n)']
}
def equation_lines(tag):
 out=[]
 for line in FORM[tag]:
  pieces=[];position=0
  for match in re.finditer(r'([A-Za-zμκρθψ][A-Za-zμκρθψ\u0300-\u036f]*)_([A-Za-zμκρθψε]+(?:,[0-9]+)?)',line):
   pieces.append(line[position:match.start()]);pieces.append(v(match.group(1),match.group(2)));position=match.end()
  pieces.append(line[position:]);out.extend(mathp([pieces]))
 return out
def table(data,widths=None):
 widths=widths or [8100//len(data[0])]*len(data[0])
 t=E.Element(qn('tbl'));pr=E.SubElement(t,qn('tblPr'))
 for key,value in [('tblW',None)]:
  w=E.SubElement(pr,qn(key));w.set(qn('w'),'8100');w.set(qn('type'),'dxa')
 borders=E.SubElement(pr,qn('tblBorders'))
 for side in ['top','left','bottom','right','insideH','insideV']:
  b=E.SubElement(borders,qn(side));b.set(qn('val'),'single');b.set(qn('sz'),'4');b.set(qn('color'),'666666')
 grid=E.SubElement(t,qn('tblGrid'))
 for width in widths:E.SubElement(grid,qn('gridCol')).set(qn('w'),str(width))
 for i,row in enumerate(data):
  tr=E.SubElement(t,qn('tr'));trpr=E.SubElement(tr,qn('trPr'));E.SubElement(trpr,qn('cantSplit'))
  if i==0:E.SubElement(trpr,qn('tblHeader'))
  for txt,width in zip(row,widths):
   c=E.SubElement(tr,qn('tc'));cp=E.SubElement(c,qn('tcPr'))
   w=E.SubElement(cp,qn('tcW'));w.set(qn('w'),str(width));w.set(qn('type'),'dxa')
   c.append(para(str(txt),bold=i==0,indent=False))
   for kn in c.findall('.//w:keepNext',N):kn.getparent().remove(kn)
 return t
def setheight(row,value):
 pr=row.find('w:trPr',N)
 if pr is None:pr=E.SubElement(row,qn('trPr'))
 for child in list(pr):
  if child.tag in [qn('trHeight'),qn('cantSplit')]:pr.remove(child)
 h=E.SubElement(pr,qn('trHeight'));h.set(qn('val'),str(value));h.set(qn('hRule'),'atLeast')
 E.SubElement(pr,qn('cantSplit'))
def clearcell(cell):
 for child in list(cell):
  if child.tag!=qn('tcPr'):cell.remove(child)
def image_paragraph(stem,maxheight=94):
 global imageid,picid
 from PIL import Image
 path=R/'figures'/(stem+'.png');assert path.exists(),path
 im=Image.open(path);width,height=im.size
 scale=min(143/width,maxheight/height)
 temp=Document();pp=temp.add_paragraph()
 pp.add_run().add_picture(str(path),width=Mm(width*scale),height=Mm(height*scale));pic=deepcopy(pp._p)
 rid='rIdBridge'+str(imageid);filename='bridge_'+str(imageid)+'.png';imageid+=1
 for blip in pic.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip'):blip.set('{'+DR+'}embed',rid)
 for dp in pic.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'):dp.set('id',str(picid));picid+=1
 pp=E.Element(qn('pPr'));j=E.SubElement(pp,qn('jc'));j.set(qn('val'),'center');pic.insert(0,pp)
 rel=E.SubElement(rels,'{'+REL+'}Relationship',Id=rid,Type=DR+'/image',Target='media/'+filename)
 parts['word/media/'+filename]=path.read_bytes()
 return pic
first=rows[20]
last=first
for index,(title,entries) in enumerate(PAGES):
 row=first if index==0 else deepcopy(first)
 cell=tc(row);clearcell(cell)
 setheight(row,12400)
 if index:main.insert(main.index(last)+1,row)
 for line in title.split('\n'):cell.append(para(line,bold=True,indent=False))
 for entry in entries:
  kind=entry[0]
  if kind in ['p','h','ref']:
   pp=para(entry[1],bold=kind=='h',indent=kind=='p',math_inline=kind!='ref')
   if kind=='ref':pp.find('w:pPr/w:jc',N).set(qn('val'),'left')
   cell.append(pp)
  elif kind=='eq':
   for pp in equation_lines(entry[1]):cell.append(pp)
  elif kind=='table':cell.append(table(entry[1],entry[2]));cell.append(para('',indent=False))
  elif kind=='image':
   cell.append(image_paragraph(entry[1],entry[3]));cell.append(para(entry[2],center=True,indent=False))
 if cell[-1].tag!=qn('p'):cell.append(para('',indent=False))
 last=row
# Source-defined resources, outcomes and budget follow the scheme.
resources=[
'本项目已有可运行的参数化CAD、接触求解与图表环境，可支持方案迭代、版本复核和数据整理。拟利用机械设计、工程训练及共享仪器条件开展车铣、精密孔加工和台架标定，具体场地、设备预约和授权在实施初期落实。',
'测量资源优先配置总力与探头独立力的同步通道，配合位移、倾角及足端接触观测。共享设备先核对量程、带宽、校准和安装影响。平台与探头尚未落实时，采用标准替代头开展机械标定。']
outcomes=[
'完成一套复合柔顺末端及刚性、单轴弹性对照件，交付接口、零件、装配、限位和标定文件。实际称重、质心与运动范围以样机记录确认。',
'完成参数识别和经实测修正的接触模型，形成含探头分流的刚度可行带、容差影响与工况图，记录失效和模型误差。',
'完成不少于270次核心台架试验与不少于30次规定边界追加，形成原始数据、处理流程、逐次试验记录和研究报告。',
'据查新和可信实测结果，力争形成1篇研究论文及1项专利申请材料。成果内容以实际研究增量为准，录用与授权按评审结果确定。']
for ri,texts,height in [(21,resources,5900),(22,outcomes,6100)]:
 cell=tc(rows[ri]);heading=deepcopy(cell.find('w:p',N));clearcell(cell);cell.append(heading);setheight(rows[ri],height)
 for txt in texts:cell.append(para(txt))
 if ri==21:cell.append(table([['资源','拟解决方式'],['常规加工与装配','校内工程训练或外协加工，留存尺寸检验'],['测力、位移与采集','优先共享或租赁，统一校准与同步'],['壁面与检测头','标准壁板、替代头及真实探头逐步替换']],[2100,6000]))
 if ri==22:cell.append(table([['验收资料','核对方法'],['结构与模型','参数、图纸、实测尺寸和版本一致'],['试验与数据','场景编号、原始测量与分析可互相追溯']],[2100,6000]))
cell=tc(rows[23]);heading=deepcopy(cell.find('w:p',N));clearcell(cell);cell.append(heading);setheight(rows[23],12400)
cell.append(para('拟申请经费20,000元，以下为任务分解估算，具体支出按学校规则、额度和实际报价调整。优先投入可重复使用的机械件、校准与测量，软件采用开源、免费或学校已有授权。'))
budget=[['支出项目','金额 / 元','对应研究任务'],['结构件与加工','6500','总装、探头芯及刚性/单轴对照件'],['弹簧、导向和关节','3500','换簧、恢复元件、限位及标准件'],['测量与标定','4500','共享设备、传感器接口、校准与采集'],['台架壁板与耗材','2500','可调壁板、耦合介质、垫片及夹具'],['调研、差旅','1200','任务调研、加工对接及检测交流'],['资料、打印、复印','800','文献、加工图与试验记录'],['论文与知识产权','1000','根据实际成果安排申请等费用'],['合计','20000','预算估算，不作为已取得报价']]
cell.append(table(budget,[2400,1300,4400]))
cell.append(para('经费与任务衔接。方案与查新阶段使用资料及调研费用；加工阶段按设计冻结结果投入结构件和标准件；标定与台架阶段优先保障测量和消耗品；成果整理费用依据实际产出执行。未经窗口、接口和校准确认，不提前集中购买完整平台。'))
cell.append(para('替代方案。若共享六维测力装置暂不可用，先用两路可校准法向测力和位移测量完成载荷分流验证，再补充切向牵引标定。若复杂近恒力芯加工成本超出预算，保留线性芯完成核心对照，并先制作低成本凸轮轮廓验证件。'))
cell.append(para('采购与验收。加工件按材料、尺寸、配合和表面要求检验，弹簧按力—位移曲线验收，测量件按量程、校准与同步能力核对。保留报价、合同、加工检验和试验用途记录，按学校财务规定分类支出。'))
# Remove paragraph keep-next at topic ends to avoid accidental chains.
for row in main.findall('w:tr',N):
 for kn in row.findall('.//w:keepNext',N):kn.getparent().remove(kn)
# Keep each diagram with its caption and each topic heading with following content.
for row in main.findall('w:tr',N)[20:20+len(PAGES)]:
 cell=tc(row)
 for pi,pp in enumerate(cell.findall('w:p',N)):
  is_heading=pi==0 or (pi==1 and len(''.join(pp.xpath('.//w:t/text()',namespaces=N)))<55 and pp.find('.//w:b',N) is not None)
  if pp.xpath('.//w:drawing',namespaces=N) or is_heading:
   ppr=pp.find('w:pPr',N)
   if ppr is None:ppr=E.SubElement(pp,qn('pPr'))
   E.SubElement(ppr,qn('keepNext')).set(qn('val'),'1')
# Continue the supplied form as full-width tables on topic boundaries.
# Explicit table boundaries keep 12pt text and make topic pagination stable in Word/LibreOffice.
technical_rows=main.findall('w:tr',N)[20:20+len(PAGES)]
for row in technical_rows:
 pr=row.find('w:trPr',N)
 for child in list(pr):
  if child.tag in [qn('trHeight'),qn('cantSplit')]:pr.remove(child)
for ri in [18,21,22,23]:
 pr=rows[ri].find('w:trPr',N)
 if pr is not None:
  for child in list(pr):
   if child.tag in [qn('trHeight'),qn('cantSplit')]:pr.remove(child)
# Reserve a compact, indivisible closing block: budget implementation plus all original approval fields.
closing_paras=tc(rows[23]).findall('w:p',N)[-3:]
for pp in closing_paras:tc(rows[23]).remove(pp)
tail_groups=[technical_rows+[rows[21],rows[22],rows[23]]]
body=main.getparent();position=body.index(main)+1
for row in list(main.findall('w:tr',N))[20:]:main.remove(row)
for group in tail_groups:
 bp=deepcopy(breakp);body.insert(position,bp);position+=1
 t=E.Element(qn('tbl'))
 for child in main:
  if child.tag in [qn('tblPr'),qn('tblGrid')]:t.append(deepcopy(child))
 for row in group:t.append(row)
 body.insert(position,t);position+=1

# Closing block uses the original approval rows without changing their content or formatting.
closing=E.Element(qn('tbl'));closing.append(deepcopy(main.find('w:tblPr',N)));closing.append(deepcopy(main.find('w:tblGrid',N)))
ctr=E.SubElement(closing,qn('tr'));ctrpr=E.SubElement(ctr,qn('trPr'));E.SubElement(ctrpr,qn('cantSplit'))
cc=E.SubElement(ctr,qn('tc'));ccpr=E.SubElement(cc,qn('tcPr'));E.SubElement(ccpr,qn('tcW')).set(qn('w'),'8928');E.SubElement(ccpr,qn('gridSpan')).set(qn('val'),'10')
for pp in closing_paras:cc.append(pp)
inner=E.SubElement(cc,qn('tbl'));inner.append(deepcopy(main.find('w:tblPr',N)));inner.append(deepcopy(main.find('w:tblGrid',N)))
for row in [rows[24],rows[25],rows[26]]:inner.append(row)
endp=para('',indent=False);spc=endp.find('w:pPr/w:spacing',N);spc.set(qn('before'),'0');spc.set(qn('after'),'0');spc.set(qn('line'),'20');spc.set(qn('lineRule'),'exact');cc.append(endp);body.insert(position,closing)

parts['word/document.xml']=E.tostring(x,xml_declaration=True,encoding='UTF-8',standalone=True)
parts['word/_rels/document.xml.rels']=E.tostring(rels,xml_declaration=True,encoding='UTF-8',standalone=True)
CT='http://schemas.openxmlformats.org/package/2006/content-types';ct=E.fromstring(parts['[Content_Types].xml'])
if not any(e.get('Extension')=='png' for e in ct):E.SubElement(ct,'{'+CT+'}Default',Extension='png',ContentType='image/png')
parts['[Content_Types].xml']=E.tostring(ct,xml_declaration=True,encoding='UTF-8',standalone=True)
OUT.parent.mkdir(exist_ok=True,parents=True)
with ZipFile(OUT,'w',ZIP_DEFLATED) as z:
 for k,b in parts.items():z.writestr(k,b)
with ZipFile(SRC) as z:
 original=E.fromstring(z.read('word/document.xml'))
 orows=original.find('w:body',N).findall('w:tbl',N)[1].findall('w:tr',N)
 for ri in list(range(6,18))+[19,24,25,26]:
  # formatting fields preserved; ignore keepNext cleanup only in newly written slots
  assert E.tostring(rows[ri])==E.tostring(orows[ri]),ri
 assert E.tostring(x.find('w:body/w:sectPr',N))==E.tostring(original.find('w:body/w:sectPr',N))
 changed=[k for k in z.namelist() if parts[k]!=z.read(k)]
 assert set(changed)<={'word/document.xml','word/_rels/document.xml.rels','[Content_Types].xml'}
(R/'build_check.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),topics=len(PAGES),rows=len(main.findall('w:tr',N)),figures=imageid-200,personnel_preserved=True,geometry_preserved=True,changed_parts=changed),ensure_ascii=False,indent=2))
print(OUT)

from lxml import etree as E
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def node(n,*children):
 e=E.Element('{'+M+'}'+n)
 for x in children:e.append(run(x) if isinstance(x,str) else x)
 return e
def run(s):
 e=node('r');rp=node('rPr');rp.append(node('sty'));rp[-1].set('{'+M+'}val','p');e.append(rp)
 wr=E.SubElement(e,'{'+W+'}rPr');f=E.SubElement(wr,'{'+W+'}rFonts');f.set('{'+W+'}ascii','Cambria Math');f.set('{'+W+'}hAnsi','Cambria Math');sz=E.SubElement(wr,'{'+W+'}sz');sz.set('{'+W+'}val','22')
 t=E.SubElement(e,'{'+M+'}t');t.text=s;return e
def seq(*s):
 e=node('e')
 for x in s:
  if isinstance(x,str):e.append(run(x))
  elif x.tag=='{'+M+'}e':
   for child in list(x):e.append(child)
  else:e.append(x)
 return e
def sub(a,b):return node('sSub',seq(a),node('sub',b))
def sup(a,b):return node('sSup',seq(a),node('sup',b))
def frac(a,b):return node('f',node('num',*list(seq(a))),node('den',*list(seq(b))))
def sqrt(a):
 p=node('radPr');h=node('degHide');h.set('{'+M+'}val','1');p.append(h);return node('rad',p,node('deg'),seq(a))
def v(a,i=None,t=False):
 e=sub(a,i) if i is not None else run(a)
 return sup(e,'T') if t else e
def formulas():
 return {
 5:[[v('Δl','i'),' = ',v('s','i',True),'(u + θ × ',v('r','i'),')']],
 6:[[v('K','i','T') if False else sup(sub('K','i'),'C'),' = ',v('T','i',True),'(',v('k','i'),v('s','i'),v('s','i',True),')',v('T','i')]],
 7:[[v('K','C'),' = ',sub('Σ','i'),v('T','i',True),'(',v('k','i'),v('s','i'),v('s','i',True),')',v('T','i'),' + ',v('K','g'),' + ',v('K','h')]],
 8:[[v('ρ','k'),' = ',frac(v('k','t'),v('k','n')),'，',v('ρ','θ'),' = ',frac(v('k','θ'),seq(v('k','n'),sup(v('L','c'),'2')))],[v('ρ','c'),' = ',frac(sub('‖K̃ − diag(K̃)‖','F'),sub('‖K̃‖','F'))]],
 9:[[v('F','n'),' = max{0, ',v('k','c'),sup('δ','p'),' + ',v('d','c'),sup('δ','p'),'δ̇}']],
 10:[['‖',v('F','t'),'‖ ≤ ',v('μ','s'),v('F','n')],['滑动： ',v('F','t'),' = −',v('μ','k'),v('F','n'),' sign(',v('v','t'),')']],
 11:[['M q̈ + C q̇ + Kq = ',v('J','c',True),v('F','c'),' + ',v('F','b')]],
 12:[[v('m','eq'),' = ',sup('Φ','T'),'MΦ；',v('c','eq'),' = ',sup('Φ','T'),'CΦ；',v('k','eq'),' = ',sup('Φ','T'),v('K','C'),'Φ']],
 13:[[v('m','eq'),'ẍ + ',v('c','eq'),'ẋ + ',v('k','eq'),'x = ',v('Q','x'),'(t)']],
 14:[[v('ω','n'),' = ',sqrt(frac(v('k','eq'),v('m','eq'))),'，ζ = ',frac(v('c','eq'),seq('2',sqrt(seq(v('k','eq'),v('m','eq'))))),'，',v('t','s'),' ≈ ',frac('4',seq('ζ',v('ω','n')))]],
 16:[[v('Π','v'),' = ',frac(seq(v('v','0'),sqrt(frac(v('m','eq'),v('k','n')))),v('δ','m')),'，',v('Π','F'),' = ',frac(v('F','0'),seq(v('k','n'),v('δ','m'))),'，',v('Π','k'),' = ',frac(v('k','t'),v('k','n'))]],
 17:[[v('Π','θ'),' = ',frac(v('θ','e'),v('θ','m')),'，',v('S','f'),' = 1 − ',frac(seq('‖',v('F','t'),'‖'),seq(v('μ','s'),v('F','n')))]],
 22:[[v('k','s'),' = ',frac(v('ΔF','s'),v('Δx','s')),'，',v('F','0'),' = ',v('k','s'),v('x','0')]],
 23:[[v('δ','req'),' = ',v('x','0'),' + ',v('δ','dyn'),' + ',v('δ','error'),' + ',v('δ','tolerance'),' ≤ ',v('δ','limit')]],
 24:[[v('m','total'),' = ',v('m','base'),' + n',v('m','spring'),' + ',v('m','platform'),' + ',v('m','probe'),' ≤ ',v('m','allow')]]
 }
def apply(tables,ns):
 for i,lines in formulas().items():
  t=tables[i];cols=t.find('w:tblGrid',ns);cs=cols.findall('w:gridCol',ns)
  widths=[8200,1154]
  for col,width in zip(cs,widths):col.set('{'+W+'}w',str(width))
  tr=t.find('w:tr',ns);cells=tr.findall('w:tc',ns)
  for tc,width in zip(cells,widths):
   tw=tc.find('w:tcPr/w:tcW',ns);tw.set('{'+W+'}w',str(width))
  tc=cells[0];ps=tc.findall('w:p',ns);pp=ps[0].find('w:pPr',ns)
  for p in ps:tc.remove(p)
  for line in lines:
   p=E.SubElement(tc,'{'+W+'}p')
   if pp is not None:
    import copy
    p.append(copy.deepcopy(pp))
   ppr=p.find('w:pPr',ns)
   if ppr is not None:
    spacing=ppr.find('w:spacing',ns)
    if spacing is not None:spacing.set('{'+W+'}before','60');spacing.set('{'+W+'}after','60')
   p.append(node('oMath',*line))

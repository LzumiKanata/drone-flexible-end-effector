import expand
from docx import Document
from docx.text.paragraph import Paragraph
from lxml import etree as E
d=Document(expand.SRC)
ps=[Paragraph(n,d._body) for n in d._element.body.xpath('.//w:p')]
for i in [45,60,69,79,83,91,98,105,111,112,113,116,125,128,142,144,170]:
 p=ps[i]
 print(i,p.text[:45], 'p',[(E.QName(x).localname,list(x.attrib.values())) for x in p._p.pPr] if p._p.pPr is not None else None,
 'rows',[[ (E.QName(x).localname,list(x.attrib.values())) for x in tr.trPr] if tr.trPr is not None else [] for tr in p._p.xpath('ancestor::w:tr')])

import expand
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from lxml import etree as E
d=Document(expand.SRC)
p=[Paragraph(n,d._body) for n in d._element.body.xpath('.//w:p')]
tbl=p[45]._p.xpath('ancestor::w:tbl')[0]
print([(E.QName(x).localname,list(x.attrib.values())) for x in tbl.tblPr])
for i,tr in enumerate(tbl.tr_lst[:32]):
 print(i,[(x.tag.split('}')[-1],list(x.attrib.values())) for x in tr.trPr] if tr.trPr is not None else [], [(tc.tcPr.grid_span,tc.width.mm,[(E.QName(z).localname,list(z.attrib.values())) for z in tc.tcPr if E.QName(z).localname in ('vMerge','tcMar')], ''.join(tc.xpath('./w:p//w:t/text()'))[:20]) for tc in tr.tc_lst])
print(tbl.tblPr.xml.split('>\n',1)[-1][:3500])
print(tbl.tr_lst[0].tc_lst[0].tcPr.xml.split('>\n',1)[-1][:2200])

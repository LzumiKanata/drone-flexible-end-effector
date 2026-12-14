from pathlib import Path
import sys
from shutil import copy2
from supplement import BLOCKS,EVIDENCE,CHECKS,LAYOUT_EVIDENCE,REPRODUCIBILITY
W40=Path(__file__).resolve().parent
base_dir=W40.parent/'noimage_merge'
source=(base_dir/'merge.py').read_text()
source=source.replace("W=Path(__file__).resolve().parent","W=Path(__file__).resolve().parent")
source=source.replace('无图片版_图表整合与格式校订_2026-12-13','无图片版_40页研究整合版_2026-12-13').replace('创新项目申报表_图表整合版','创新项目申报表_40页研究整合版')
source=source.replace("photo(p[i],file,f'图 {fig}',153)","photo(p[i],file,f'图 {fig}',(143 if fig in {'4-6','4-7'} else 153))")
source=source.replace("    doc.core_properties.keywords=OWNER","    fix_front(p)\n    enrich(doc,p)\n    doc.core_properties.keywords=OWNER")
source=source.replace('assert len(d.inline_shapes)==20','assert len(d.inline_shapes)==20+len(EVIDENCE)')
source=source.replace("'additional_figures':3,'additional_editable_tables':1","'additional_figures':3+len(EVIDENCE),'additional_editable_tables':1+len(CHECKS)")
source=source.replace("    assert total==20,total","    assert total==20+len(EVIDENCE),total\n    assert len(raw.pages)==40,len(raw.pages)")
source=source.replace("W/'art/4-1.png'","base_dir/'art/4-1.png'").replace("W/'art'/f","base_dir/'art'/f")
source=source.replace("W/'无图片版.pdf'","base_dir/'无图片版.pdf'")
source=source.replace("def publish():","""    for key,cap,post,test in EVIDENCE:
        copy2(SUM/'单图'/f'图{key}.png',assets/f'{cap.split("  ",1)[0]}_源图.png')

def publish():""")
source=source.split("if __name__=='__main__':",1)[0]
exec(compile(source,__file__,'exec'))

def fix_front(paragraphs):
    table=paragraphs[45]._p.xpath('ancestor::w:tbl')[0]
    original_rows=table.tr_lst[:18]
    for start,end in ((0,6),(6,12),(12,18)):
        part=OxmlElement('w:tbl')
        part.append(deepcopy(table.tblPr))
        part.append(deepcopy(table.tblGrid))
        for row in original_rows[start:end]:
            part.append(row)
        table.addprevious(part)
        gap=OxmlElement('w:p')
        part.addnext(gap)
        fmt=Paragraph(gap,None).paragraph_format
        fmt.space_after=Pt(0)
        fmt.space_before=Pt(0)
        fmt.line_spacing=Pt(5)

def detail(pivot,doc,title,body):
    current=line_after(pivot,doc,title,11.5,True,keep=True)
    for value in body:
        current=line_after(current,doc,value,11)
        layout(current,after=5,first=22)
    return current

def enrich(doc,paragraphs):
    for index in (217,463):
        paragraphs[index].paragraph_format.page_break_before=True
    indexes={}
    for index,title,items in BLOCKS+LAYOUT_EVIDENCE:
        current=paragraphs[index]
        if index==194:
            # Start after the existing summary and original pair of evidence figures.
            while current._p.getnext() is not None:
                nxt=current._p.getnext()
                val=Paragraph(nxt,doc._body)
                if val.text.startswith('1.4'):break
                current=val
        indexes[index]=detail(current,doc,title,items)
    for index,caption,rows in CHECKS:
        pivot=indexes.get(index,paragraphs[index])
        cap=line_after(pivot,doc,caption,10.5,True,True,True)
        if index==465:
            cap.paragraph_format.page_break_before=True
        nested_table(doc,cap,rows,(34,55,62))
    anchor=indexes[327]
    anchor=line_after(anchor,doc,'前期机械证据与分级复核',11.5,True,keep=True)
    anchor=line_after(anchor,doc,'以下各图列示前期计算及 CAD 派生证据。章内拟建台架的设计用于复核相应假设，飞行控制和近壁气动试验按本章其他环节独立开展。',11)
    for key,caption,post,test in EVIDENCE:
        f=put_after(anchor,doc)
        photo(f,SUM/'单图'/f'图{key}.png',caption,153)
        f.paragraph_format.keep_with_next=True
        c=line_after(f,doc,caption,10.5,True,True)
        p=line_after(c,doc,post,11)
        layout(p,after=5,first=22)
        anchor=line_after(p,doc,test,11)
        layout(anchor,after=6,first=22)
    detail(anchor,doc,*REPRODUCIBILITY)

if __name__=='__main__':
    (publish if '--publish' in sys.argv else build)()

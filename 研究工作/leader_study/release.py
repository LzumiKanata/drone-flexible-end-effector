from pathlib import Path
from pypdf import PdfReader, PdfWriter
from zipfile import ZipFile
from PIL import Image
import hashlib,json,re

ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'outputs/组长竞选学习资料_2026-12-09'
items=[('illustrated_main','01_系统学习讲义',25),('illustrated_training','02_六个半小时学习与答辩训练',9),('illustrated_quick','03_会前速查',2)]
owner='项目团队'
checks=[]
for directory,name,pages in items:
    src=ROOT/'work/leader_study'/directory/(name+'.pdf')
    r=PdfReader(src);assert len(r.pages)==pages
    w=PdfWriter(clone_from=r)
    w.add_metadata({'/Author':owner,'/Ownership':owner,'/Title':name,'/Subject':'组会学习资料；外部论文权利与归属仍按原来源'})
    dst=OUT/(name+'.pdf')
    with dst.open('wb') as f:w.write(f)
    q=PdfReader(dst)
    assert [p.extract_text() for p in r.pages]==[p.extract_text() for p in q.pages]
    for a,b in zip(r.pages,q.pages):assert a.get_contents().get_data()==b.get_contents().get_data()
    assert q.metadata['/Ownership']==owner
    assert not any(owner in p.extract_text() for p in q.pages)
    checks.append({'file':dst.name,'pages':pages,'visible_content_unchanged':True,'ownership_metadata_verified':True})
    with ZipFile(OUT/(name+'.docx')) as z:
        assert owner in z.read('docProps/core.xml').decode()
        assert owner not in z.read('word/document.xml').decode()
        assert z.testzip() is None

main=PdfReader(OUT/'01_系统学习讲义.pdf')
main_source=(OUT/'01_系统学习讲义.md').read_text()
image_paths=re.findall(r'^!\[[^\]]+\]\(([^)]+)\)',main_source,re.M)
external_references=len(re.findall(r'^\[R\d+\]',main_source,re.M))
assert len(image_paths)==8 and external_references==22
figure_titles=[
    '图1 船舱现场贴壁', '图2 四旋翼贴墙静力', '图3 被动转动与对准',
    '图4 超声回波与时间堆叠', '图5 背壁回波误选', '图6 接触检测状态机',
    '图7 磁吸探头脱离', '图8 主动轮贴面扫查',
]
figure_pages={}
for i,page in enumerate(main.pages,1):
    figures=re.findall(r'^图 *([1-8])　',page.extract_text(),re.M)
    for figure in figures:
        assert int(figure) not in figure_pages
        figure_pages[int(figure)]=i
assert sorted(figure_pages)==list(range(1,9))

# Compare image pixels from the publication and the user-facing copies.
for master in sorted((ROOT/'work/leader_study/literature').glob('sensors-*.png')):
    figure=master.stem.split('-')[-1][-2:]
    copy,=list((OUT/'论文图源').glob(f'veenstra_2026_图{figure}_*.png'))
    assert copy.read_bytes()==master.read_bytes()
with Image.open(OUT/'示意图/贴墙静力示意.png') as analytic_figure:
    assert analytic_figure.info['Ownership']==owner

w=PdfWriter()
order=['03_会前速查','01_系统学习讲义','02_六个半小时学习与答辩训练']
for name in order:
    start=len(w.pages)
    w.append(str(OUT/(name+'.pdf')),import_outline=False)
    chapter=w.add_outline_item(name[3:],start)
    if name==order[1]:
        for j,title in enumerate(figure_titles,1):
            w.add_outline_item(title,start+figure_pages[j]-1,parent=chapter)
w.add_metadata({'/Author':owner,'/Ownership':owner,'/Title':'组会学习合订本','/Subject':'速查2页、图解讲义25页、训练9页'})
with (OUT/'00_学习资料合订本.pdf').open('wb') as f:w.write(f)
merged=PdfReader(OUT/'00_学习资料合订本.pdf')
assert len(merged.pages)==36
assert [p.extract_text() for p in merged.pages[2:27]]==[p.extract_text() for p in main.pages]
def links(reader):
    return {
        str(action.get('/URI'))
        for page in reader.pages
        for annot in page.get('/Annots',[])
        if (action:=annot.get_object().get('/A')) and action.get('/URI')
    }
assert len(links(main))==29 and links(main)==links(merged)

# Read-only integrity check of the earlier meeting delivery.
frozen=ROOT/'outputs/组会材料_桥梁检测末端_2026-12-07'
manifest=json.loads((frozen/'.交付核验.json').read_text())
bad=[p for p,h in manifest['sha256'].items() if hashlib.sha256((frozen/p).read_bytes()).hexdigest()!=h]
assert not bad,bad

readme='''# 学习资料使用说明

整夹复制到U盘即可。讲义图片、图注和训练题可以离线阅读，论文链接需要网络。

先打开《六个半小时学习与答辩训练》第1页，按390分钟路线学习。使用合订本时，第1—2页为速查，第3—27页为图解讲义，第28—36页为训练。左侧书签可以跳到分册和每张图，各部分页脚显示分册页码。

讲义嵌入7组论文原图和1张黑白贴墙受力教学图。优先看分册第5页的整机受力、第10页的超声回波及误选案例、第13页的状态机、第17页的磁吸脱离。第18页的研究对照表选录已有论文的读数稳定时间。图注给出作者、原图号和许可，独立原图与出处放在“论文图源”。

三份材料均提供PDF、Word及Markdown。讲义有22条外部来源和7张重点论文阅读卡。训练含8道计算练习、32道追问与三轮模拟。

项目探头、力窗口、无人机和控制参数待确认。讲义列明设计假设、本地数值研究、待做实测和外部论文的核读范围。

“项目团队”元数据标记用于学习材料的整理和自绘示意图。论文原图保留作者署名与原许可。

<!-- 项目团队 -->
'''
(OUT/'00_先读说明.md').write_text(readme)

for md in OUT.glob('*.md'):
    text=md.read_text();assert owner in text
    assert '国家级大创' not in text
report={'date':'2026-12-09','ownership':owner,'documents':checks,'merged_pages':36,'external_references':22,'figure_pages':figure_pages,'paper_figure_groups':7,'teaching_diagrams':1,'calculation_exercises':8,'oral_questions':32,'frozen_files_readonly_verified':len(manifest['sha256']),'new_archives':0,'review':'已逐页检查图解讲义、训练与速查。图注、出处、论文许可及合订链接已核对。'}
report['sha256']={str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.rglob('*') if p.is_file() and not p.name.startswith('.')}
(OUT/'.交付核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(ROOT/'work/leader_study/progress.json').write_text(json.dumps({'status':'complete','objective':'12月10日组会项目学习资料','delivery':str(OUT),'report':report},ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='sha256'},ensure_ascii=False,indent=2))

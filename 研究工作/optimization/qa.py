from pathlib import Path
from pypdf import PdfReader
from PIL import Image,ImageDraw,ImageFont
import json,sys
ROOT=Path(__file__).resolve().parent
font=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',22)
for stem in (sys.argv[1:] or ['original_cjk_render','revised_render']):
 d=ROOT/stem; pdf=next(d.glob('*.pdf'));r=PdfReader(pdf);ts=[p.extract_text() or '' for p in r.pages]
 (ROOT/(stem+'_text.txt')).write_text('\n'.join(f'\n===第{i+1}页===\n{t}' for i,t in enumerate(ts)))
 print(stem,len(ts),'页')
 ps=sorted(d.glob('page-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
 for st in range(0,len(ps),4):
  canvas=Image.new('RGB',(2000,2900),'#ddd');dr=ImageDraw.Draw(canvas)
  for j,p in enumerate(ps[st:st+4]):
   im=Image.open(p).convert('RGB');im.thumbnail((980,1400));x=j%2*1000;y=j//2*1450;canvas.paste(im,(x+(1000-im.width)//2,y));dr.text((x+20,y+1410),f'第{st+j+1}页',font=font,fill='black')
  canvas.save(ROOT/f'{stem}_sheet_{st//4:02d}.jpg',quality=90)
 if stem.startswith('revised_render'):
  headings=['一、项目背景与问题提出','二、国内外研究现状与趋势','三、研究目标、主要内容与创新假设','四、研究方案与关键技术路线','五、项目实施计划与团队分工','六、预期成果与考核指标','七、经费预算与条件保障','八、风险识别与应对措施','九、知识产权、伦理与数据管理','十、育人价值与应用前景','参考文献','附录  提交前核对与补充信息']
  mapping={}
  for h in headings:
   hits=[i+1 for i,t in enumerate(ts) if h.replace(' ','') in t.replace(' ','').replace('\n','')]
   mapping[h]=hits
  print(mapping);(ROOT/'render_headings.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2))

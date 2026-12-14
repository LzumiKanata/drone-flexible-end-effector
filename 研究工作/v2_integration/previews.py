from pathlib import Path
from PIL import Image,ImageChops,PngImagePlugin
from pypdf import PdfReader,PdfWriter
import pypdfium2
W=Path(__file__).resolve().parent
for old,new in [('图01_工程线图','图01_无人机与探头集成'),('图21_离散边界对照','图21_离散边界对照')]:
    source=W/'build'/f'{old}.pdf'
    with pypdfium2.PdfDocument(source) as doc:
        raw=doc[0].render(scale=4).to_pil().convert('RGB')
    l,t,r,b=ImageChops.difference(raw,Image.new('RGB',raw.size,'white')).getbbox()
    l,t,r,b=l-20,t-20,r+20,b+20
    im=raw.crop((l,t,r,b))
    i=PngImagePlugin.PngInfo()
    i.add_itxt('Ownership','项目团队')
    im.save(W/f'{new}.png',pnginfo=i)
    pdf=PdfReader(source)
    page=pdf.pages[0]
    h=float(page.mediabox.height)
    page.cropbox.lower_left=(l/4,h-b/4)
    page.cropbox.upper_right=(r/4,h-t/4)
    writer=PdfWriter()
    writer.add_page(page)
    writer.add_metadata({'/Title':new,'/Ownership':'项目团队'})
    writer.write(W/f'{new}_矢量.pdf')
c=Image.new('RGB',(1200,880),'#eee')
for a,b in [('图01_无人机与探头集成',(0,0,1200,350)),('图02_技术路线与判据',(0,350,600,530)),('图18_试验与异常处置',(600,350,600,530))]:
    x,y,w,h=b
    im=Image.open(W/f'{a}.png').convert('RGB')
    im.thumbnail((w-18,h-18))
    c.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
c.save(W/'校核.jpg',quality=93)

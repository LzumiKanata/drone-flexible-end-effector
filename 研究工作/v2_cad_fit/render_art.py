from pathlib import Path
from PIL import Image,ImageChops,PngImagePlugin
import pypdfium2
from pypdf import PdfReader,PdfWriter
W=Path(__file__).resolve().parent
p=W/'图01_工程线图.pdf'
with pypdfium2.PdfDocument(p) as doc:
 im=doc[0].render(scale=5).to_pil().convert('RGB')
l,t,r,b=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox()
l,t,r,b=l-25,t-25,r+25,b+25
im=im.crop((l,t,r,b))
tags=PngImagePlugin.PngInfo()
tags.add_itxt('Ownership','项目团队')
im.save(W/'图01_整机轴测与探头端视.png',pnginfo=tags)
im.thumbnail((1024,610))
im.save(W/'图01_预览.png',pnginfo=tags)
source=PdfReader(p)
page=source.pages[0]
h=float(page.mediabox.height)
page.cropbox.lower_left=(l/5,h-b/5)
page.cropbox.upper_right=(r/5,h-t/5)
output=PdfWriter()
output.add_page(page)
output.add_metadata({'/Ownership':'项目团队','/Title':'整机轴测与探头端视'})
output.write(W/'图01_整机轴测与探头端视_矢量.pdf')

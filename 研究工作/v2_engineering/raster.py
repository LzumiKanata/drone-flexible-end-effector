from pathlib import Path
from PIL import Image, ImageChops, PngImagePlugin
from pypdf import PdfReader, PdfWriter
import pypdfium2 as pdfium

HERE = Path(__file__).resolve().parent
sheet = Image.new("RGB",(960,900),"#EEEEEE")
for i,n in enumerate((1,14,16)):
    path = HERE / f"图{n:02d}_工程线图.pdf"
    with pdfium.PdfDocument(path) as doc:
        scale = 4
        im = doc[0].render(scale=scale).to_pil().convert("RGB")
    box = ImageChops.difference(im,Image.new("RGB",im.size,"white")).getbbox()
    l,t,r,b = box
    assert r-l > 300 and b-t > 160
    l,t,r,b = l-16,t-16,r+16,b+16
    cropped = im.crop((l,t,r,b))
    metadata=PngImagePlugin.PngInfo()
    metadata.add_itxt("Ownership","项目团队")
    cropped.save(path.with_suffix(".png"),pnginfo=metadata)
    cropped.thumbnail((926,280))
    sheet.paste(cropped,((960-cropped.width)//2,i*300+(300-cropped.height)//2))
    reader = PdfReader(path)
    page = reader.pages[0]
    h = float(page.mediabox.height)
    page.cropbox.lower_left = (l/scale, h-b/scale)
    page.cropbox.upper_right = (r/scale, h-t/scale)
    writer=PdfWriter()
    writer.add_page(page)
    writer.add_metadata({"/Title":f"图{n:02d} 工程线图","/Ownership":"项目团队"})
    with (HERE/f"图{n:02d}_工程线图_矢量.pdf").open("wb") as stream:
        writer.write(stream)
sheet.save(HERE/"检查.png")

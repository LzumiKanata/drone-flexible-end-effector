from pathlib import Path
import json
import sys
from PIL import Image, ImageChops, PngImagePlugin
import pypdfium2
from pypdf import PdfReader, PdfWriter

folder = Path(sys.argv[1])
source = folder / "数值图表_可编辑.pdf"
order = json.loads((folder/"order.json").read_text())
reader = PdfReader(source)
writer = PdfWriter()
with pypdfium2.PdfDocument(source) as pdf:
    assert len(pdf) == len(order), (len(pdf), order)
    for i, number in enumerate(order):
        page = pdf[i]
        scale = 4
        rendered = page.render(scale=scale).to_pil().convert("RGB")
        l, t, r, b = ImageChops.difference(
            rendered, Image.new("RGB", rendered.size, "white")).getbbox()
        l, t, r, b = max(0, l-20), max(0, t-20), min(rendered.width, r+20), min(rendered.height,b+20)
        cropped = rendered.crop((l,t,r,b))
        metadata = PngImagePlugin.PngInfo()
        metadata.add_itxt("Ownership", "项目团队")
        cropped.save(folder/f"图{number:02d}.png", pnginfo=metadata)
        reader_page = reader.pages[i]
        height = float(reader_page.mediabox.height)
        reader_page.cropbox.lower_left = (l/scale, height-b/scale)
        reader_page.cropbox.upper_right = (r/scale, height-t/scale)
        writer.add_page(reader_page)
        writer.add_outline_item(f"图{number:02d}",i)
        print(number, cropped.size)
writer.add_metadata({"/Title": "创新项目申报表数值图", "/Ownership": "项目团队"})
writer.write(folder/"新版数值图_矢量图册.pdf")

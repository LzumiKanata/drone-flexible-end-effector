"""Copy authorized paper originals and crop figures from the cited arXiv PDFs."""

from pathlib import Path
from shutil import copy2

import pypdfium2


WORK = Path(__file__).resolve().parent
DOWNLOADS = WORK / "literature"
FIGURES = WORK.parents[1] / "outputs/组长竞选学习资料_2026-12-09/论文图源"
FIGURES.mkdir(parents=True, exist_ok=True)

PUBLISHER_FIGURES = {
    "001": "veenstra_2026_图01_现场贴壁.png",
    "005": "veenstra_2026_图05_状态机.png",
    "006": "veenstra_2026_图06_探头脱离.png",
    "008": "veenstra_2026_图08_错选回波.png",
    "012": "veenstra_2026_图12_超声回波.png",
}
for figure, name in PUBLISHER_FIGURES.items():
    copy2(DOWNLOADS / f"sensors-{figure}.png", FIGURES / name)


def crop_panel(source, page_number, preview_bounds, output_file):
    with pypdfium2.PdfDocument(DOWNLOADS / source) as pdf:
        page = pdf[page_number - 1]
        # Boxes were read from the 1.1 px/pt full-page proof. Crop the graphic
        # bounds only and retain the source panel labels.
        left, top, right, bottom = (position / 1.1 for position in preview_bounds)
        box = left, page.get_height() - bottom, page.get_width() - right, top
        bitmap = page.render(scale=5, crop=box)
        bitmap.to_pil().save(FIGURES / output_file)


crop_panel("hui_2024.pdf", 2, (342, 55, 622, 181), "hui_2024_图02_被动对准.png")
crop_panel("hui_2023.pdf", 6, (146, 124, 530, 247), "hui_2023_图04图05_滑动扫查.png")

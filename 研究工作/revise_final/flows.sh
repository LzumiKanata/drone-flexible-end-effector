set -e
py=~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
python3 work/revise_final/flows.py
python3 work/revise_final/draw.py
FONTCONFIG_FILE="$PWD/work/optimization/fonts/fonts.conf" soffice "-env:UserInstallation=file://$(mktemp -d /private/tmp/qdraw.XXXXXX)" --headless --convert-to pdf --outdir work/revise_final/figures work/revise_final/figures/*.fodg
"$py" - <<'PY'
from pathlib import Path
import pypdfium2
from PIL.PngImagePlugin import PngInfo
for file in Path('work/revise_final/figures').glob('图4-?.pdf'):
    doc=pypdfium2.PdfDocument(file)
    assert len(doc)==1
    tag=PngInfo()
    tag.add_itxt('Ownership','项目团队原创')
    doc[0].render(scale=3.4).to_pil().convert('RGB').save(file.with_suffix('.png'),pnginfo=tag)
PY

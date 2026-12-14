from pathlib import Path
import re, numpy as np, pypdfium2 as pdf
from pypdf import PdfReader
path=next(Path('work/revise_final/render').glob('*.pdf'))
r=PdfReader(path)
d=pdf.PdfDocument(path)
print('pages',len(r.pages))
with path.with_suffix('.layout.txt').open('w') as f:
 for i,p in enumerate(r.pages):
    a=np.asarray(d[i].render(scale=1).to_pil().convert('L'))
    row_in=np.sum(a[:,118:495]<200,axis=1)
    row_in[(row_in>370) | (row_in<5)]=0
    y=np.where(row_in)[0]
    content=p.get_contents()
    count=sum(1 for v,op in content.operations if op==b'Do') if content is not None else 0
    t=p.extract_text()
    heads=re.findall(r'(?:^|\n)(\d\.[0-9.]+[^\n]{3,45}|图\s*[1-4]-[0-9]{1,2}[^\n]{3,40}|表\s*[1-4]-[0-9]{1,2}[^\n]{3,40})',t)
    print(f'{i+1:2} {len(t.strip()):4} {count} {y[0] if len(y) else 0:3}-{y[-1] if len(y) else 0:3} {heads[:5]}')
    f.write(f'\nPAGE {i+1}\n{t}\n')

"""在仓库中新增或改名文件后运行；只更新资料目录，不修改研究文件。"""
from pathlib import Path
from urllib.parse import quote
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/检索目录'

def page(name, title, files):
    lines = ['# ' + title, '', '[返回资料检索](../../资料检索.md)', '',
             '用 Ctrl+F（Mac 用 ⌘F）查名称和路径；这里不检索文档正文。', '',
             f'共 {len(files)} 个文件。', '', '| 文件 | 所在目录 |', '|---|---|']
    for p in files:
        label = Path(p).name.replace('|', '｜')
        lines.append(f'| [{label}](../../{quote(p, safe="/")}) | {str(Path(p).parent).replace("|", "｜")} |')
    (OUT / name).write_text('\n'.join(lines) + '\n', encoding='utf-8')

def family(stem, title, files):
    if len(files) <= 350:
        page(stem + '.md', title, files)
        return
    lines = ['# ' + title, '', '[返回资料检索](../../资料检索.md)', '',
             f'共 {len(files)} 个条目，按路径排序。每页不超过 350 个文件；不包含索引页面自身。', '']
    for i in range(0, len(files), 350):
        name = f'{stem}_{i // 350 + 1:02d}.md'
        batch = files[i:i + 350]
        page(name, f'{title} · 第 {i // 350 + 1} 部分', batch)
        lines.append(f'- [第 {i // 350 + 1:02d} 部分 · {len(batch)} 个文件]({name})')
    (OUT / (stem + '.md')).write_text('\n'.join(lines) + '\n', encoding='utf-8')

def main():
    raw = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=ROOT)
    files = sorted({p for p in raw.decode('utf-8').split('\0')
                    if p and (ROOT / p).is_file() and not p.startswith('docs/检索目录/')})
    OUT.mkdir(parents=True, exist_ok=True)
    # 仅移除本脚本生成的旧目录页，防止删除文件后留下过期分册。
    names = ('全部资料目录', '全部文件目录', '研究与绘图源码', '文稿与图册', '可编辑图源', '研究数据与检查记录')
    for p in OUT.glob('*.md'):
        if any(p.stem == n or p.stem.startswith(n + '_') for n in names): p.unlink()
    family('全部资料目录', '全部资料目录', files)
    kinds = [
        ('研究与绘图源码', {'.py', '.m', '.tex', '.sh'}),
        ('文稿与图册', {'.docx', '.pdf', '.pptx'}),
        ('可编辑图源', {'.drawio', '.vsz', '.key', '.fodg', '.svg', '.dxf', '.blend'}),
        ('研究数据与检查记录', {'.csv', '.json'}),
    ]
    for title, extensions in kinds:
        selected = [p for p in files if Path(p).suffix.lower() in extensions]
        family(title, title + '目录', selected)
        print(title, len(selected))
    print('全部资料', len(files))

if __name__ == '__main__': main()

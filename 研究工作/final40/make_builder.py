from pathlib import Path
p=Path('work/research/build_application.py').read_text()
p=p[:p.index("s=json.loads((R/'results/summary.json')")]
p=p.replace("from content import TITLE,INTRO,SCHEME,RESOURCES,OUTCOMES,BUDGET","from content import TITLE,INTRO,PAGES\nimport importlib.util")
p=p.replace("sys.path.insert(0,str(R.parent/'optimization'))","sys.path.insert(0,str(R.parent/'optimization'))")
p=p.replace("outputs/创新项目申报表_原创研究与模型优化版.docx","outputs/01_申报书/创新项目申报书_40页完整版.docx")
Path('work/final40/build.py').write_text(p)

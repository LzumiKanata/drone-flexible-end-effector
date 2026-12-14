from pathlib import Path
import sys
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent/'v2_paper_figures'))
import build_charts as charts
charts.WORK=W
charts.GRAY=['#252525','#0072B2','#B44B13','#007F68']
charts.main()
src=(W.parent/'v2_figure_review/plot_boundary.py').read_text()
src=src.replace('DEST = WORK / "figures"','DEST = WORK')
src=src.replace('"#161616", "#161616"','"#252525", "#252525"').replace('"#676767", "#383838"','"#0072B2", "#0072B2"').replace('"#A8A8A8", "#424242"','"#B44B13", "#B44B13"')
__file__=str(W/'plot_boundary.py')
exec(compile(src,__file__,'exec'))

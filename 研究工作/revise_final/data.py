from pathlib import Path
import csv
import json
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'v2_paper_figures'))
import build_charts as chart

base = here.parents[1]/'outputs/无图片版_40页研究整合版_2026-12-13/图源与仿真数据'
def boundary():
    source = base/'边界模型CSV.csv'
    rows=chart.read_csv(source)
    cases=chart.column(rows,'case')
    assert cases==list(range(1,9))
    panels=[]
    for title,metric,lab,limits,refs in [
        ('(a) 抗滑余量','margin_N','保守摩擦余量 / N',(-.25,1.25,.25),[0]),
        ('(b) 稳定探头力','probe_N','稳定探头力 / N',(.7,1.3,.1),[.8,1.2])]:
        plots=[chart.guide([.5,8.5],[v,v]) for v in refs]
        for i,label in enumerate(('P0','Q','QF')):
            plots.append(chart.series(label,[c+.16*(i-1) for c in cases],
              chart.column(rows,f'{label}_{metric}'),i,markers=True,line=False))
        panels.append(chart.pane(title,'规定工况编号',lab,(.5,8.5,1),limits,plots))
    chart.audit(21,[source],'8个原场景逐项保留；同编号的横向间距仅用于清楚显示。')
    return panels

import inspect
source=inspect.getsource(chart.chart)
source=source.replace('"size": 12','"size": 14').replace('"size": 10','"size": 12').replace('"size": 13','"size": 15')
source=source.replace('4 if number == 22 else 5 if number == 23 else 6','4 if number == 22 else 7')
source=source.replace('"#DADADA"','"#E0E6EA"').replace('"#9A9A9A"','"#82898C"')
source=source.replace('    result.set_legend', '''    if number==21:
        result.set_x_axis({"name":panel["xname"],"min":0,"max":9,"major_unit":1,
           "label_position":"low","num_format":"[=0]\\\\ ;[=9]\\\\ ;0",
           "name_font":axis_font,"num_font":tick_font,"crossing":"min",
           "line":{"color":"#333333","width":.8}})
    result.set_legend''')
exec(source,chart.__dict__)
chart.GRAY=['#245675','#A25516','#007B70','#4D6175']
chart.DASH=['solid','dash','dash_dot','dot']
make={5:chart.budgets,6:chart.gravity,7:chart.tolerance,11:chart.inertia,
      20:chart.joint_distribution,21:boundary,22:chart.crossed}
dest=here/'figures'
book=chart.xlsxwriter.Workbook(dest/'数值图表_可编辑.xlsx')
book.set_properties({'title':'桥梁壁面检测申报书数值图','keywords':'项目团队'})
pages={n:book.add_worksheet(f'图{n:02d}') for n in make}
header=book.add_format({'bold':True,'bg_color':'#E7EFF4'})
for n,builder in make.items():
    panels=builder()
    page=pages[n]
    data=book.add_worksheet(f'数据{n:02d}')
    data.set_column(0,35,26)
    data.hide()
    ci=0
    for i,panel in enumerate(panels):
        if n==6 and i==1:
            panel['title']='(b) 残余载荷约束（局部）'
            panel['xlim']=(0,.18,.03)
            panel['ylim']=(250,650,100)
        graph,ci=chart.chart(book,data,header,n,i,panel,ci,810 if len(panels)==1 else 490)
        page.insert_chart(0,2 if len(panels)==1 else 10*i,graph)
    page.set_column_pixels(0,19,50)
    page.hide_gridlines(2)
    page.set_landscape()
    page.set_paper(9)
    page.set_margins(.14,.14,.14,.14)
    page.center_horizontally()
    page.fit_to_pages(1,1)
    page.print_area(0,0,17,19)
book.close()
(dest/'sources.json').write_text(json.dumps(chart.ledger,ensure_ascii=False,indent=2))
(dest/'order.json').write_text(json.dumps(list(make)))

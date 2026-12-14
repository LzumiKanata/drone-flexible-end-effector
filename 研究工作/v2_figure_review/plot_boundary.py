"""Create two native spreadsheet scatter charts from the recorded cases."""
from pathlib import Path
import csv
import shutil

import xlsxwriter

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
SOURCE = (ROOT / "outputs/组会材料_桥梁检测末端_2026-12-07"
          / "05_数据与研究记录/boundary_traceable.csv")
DEST = WORK / "figures"

with SOURCE.open() as stream:
    data = list(csv.DictReader(stream))
assert [int(row["case"]) for row in data] == list(range(1, 9))
polished = DEST / "图21_离散边界对照.xlsx"
book = xlsxwriter.Workbook(polished)
book.set_properties({"title": "八个规定边界工况的数值对照", "author": "项目团队"})
page = book.add_worksheet("图版")
table = book.add_worksheet("数值场景")
heading = book.add_format({"bold": True, "font_name": "Arial", "bg_color": "#EBEBEB"})
for column, key in enumerate(data[0]):
    table.write(0, column, key, heading)
    for j, record in enumerate(data, 1):
        table.write_number(j, column, float(record[key]))
table.set_column(0, len(data[0])-1, 17)
table.freeze_panes(1, 1)
table.write_row(0, 11, ["辅助x", "零摩擦余量", "研究力窗下限", "研究力窗上限"], heading)
for j, bound_x in enumerate((0.5, 8.5), 1):
    table.write_row(j, 11, [bound_x, 0, 0.8, 1.2])
table.set_column(11, 14, 16)
table.write_row(0, 16, ["P0 横向显示位置", "Q 横向显示位置", "QF 横向显示位置"], heading)
for j, record in enumerate(data, 1):
    case = int(record["case"])
    table.write_row(j, 16, [case-0.17, case, case+0.17])
table.set_column(16, 18, 19)
axis_font = {"name": "PingFang SC", "size": 11, "color": "#252525"}
tick_font = {"name": "Arial", "size": 10, "color": "#252525"}
series = [
    ("P0", "circle", "#161616", "#161616"),
    ("Q", "square", "#676767", "#383838"),
    ("QF", "diamond", "#A8A8A8", "#424242"),
]


def make_chart(title, axis_title, columns, limits, references):
    chart = book.add_chart({"type": "scatter", "subtype": "straight_with_markers"})
    for reference in references:
        chart.add_series({
            "name": "判据", "categories": ["数值场景", 1, 11, 2, 11],
            "values": ["数值场景", 1, reference, 2, reference],
            "marker": {"type": "none"},
            "line": {"color": "#666666", "width": 1, "dash_type": "dash"},
        })
    for offset_column, ((name, marker, fill, outline), column) in enumerate(zip(series, columns), 16):
        chart.add_series({
            "name": name, "categories": ["数值场景", 1, offset_column, 8, offset_column],
            "values": ["数值场景", 1, column, 8, column], "line": {"none": True},
            "marker": {"type": marker, "size": 7, "border": {"color": outline, "width": 1.1},
                       "fill": {"color": fill}},
        })
    chart.set_title({"name": title, "name_font": {"name": "PingFang SC", "size": 12, "bold": True}})
    chart.set_x_axis({"name": "规定工况编号", "name_font": axis_font, "num_font": tick_font,
                     "min": 0, "max": 9, "major_unit": 1,
                     "label_position": "low",
                     "major_gridlines": {"visible": False}, "line": {"color": "#373737"},
                     "crossing": limits[0], "num_format": "[=0]\\ ;[=9]\\ ;0"})
    axis = {"name": axis_title, "name_font": axis_font, "num_font": tick_font,
            "min": limits[0], "max": limits[1], "major_unit": limits[2], "crossing": "min",
            "major_gridlines": {"visible": True, "line": {"color": "#D7D7D7", "width": 0.65}},
            "line": {"color": "#373737"}}
    chart.set_y_axis(axis)
    chart.set_legend({"position": "bottom", "font": tick_font,
                      "delete_series": list(range(len(references)))})
    chart.set_plotarea({"border": {"color": "#AAAAAA", "width": 0.65}, "fill": {"color": "#FFFFFF"}})
    chart.set_chartarea({"border": {"none": True}, "fill": {"color": "#FFFFFF"}})
    chart.set_size({"width": 497, "height": 323})
    return chart


page.hide_gridlines(2)
page.set_column(0, 19, 7)
page.insert_chart("A1", make_chart("(a) 抗滑余量", "末段保守摩擦余量 / N",
                                   [4, 6, 8], (-0.25, 1.25, 0.25), [12]))
page.insert_chart("K1", make_chart("(b) 探头力窗口", "稳定段探头力 / N",
                                   [5, 7, 9], (0.70, 1.30, 0.10), [13, 14]))
page.set_paper(9)
page.set_landscape()
page.set_margins(0.15, 0.15, 0.18, 0.18)
page.print_area(0, 0, 18, 19)
page.fit_to_pages(1, 1)
page.center_horizontally()
page.set_header("")
page.set_footer("")
table.hide()
book.close()
shutil.copyfile(SOURCE, DEST / "图21_同编号数值输入.csv")

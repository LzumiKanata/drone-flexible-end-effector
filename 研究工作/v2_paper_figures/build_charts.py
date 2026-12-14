from pathlib import Path
from collections import defaultdict
from decimal import Decimal
import itertools
import ast
import csv
import hashlib
import json
import math
import sys

import xlsxwriter

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
OLD = ROOT / "work/final40/figures"
REV = ROOT / "work/revision_comments/figures"
RESEARCH = ROOT / "work/research_v5"
DATA = ROOT / "outputs/02_研究数据"
SOURCE = ROOT / "outputs/申报表V2_图表优化_2026-12-12/图表源文件"
STAGE = "--stage" in sys.argv
ORDER = [19, 20, 22] if STAGE else [5, 6, 7, 11, 12, 13, 19, 20, 22, 23]
GRAY = ["#141414", "#494949", "#747474", "#303030"]
DASH = ["solid", "dash", "dot", "dash_dot"]
MARKERS = ["circle", "square", "triangle"]
ledger = defaultdict(list)


def audit(numero, files, check):
    for path in files:
        ledger[numero].append({"source": str(path.relative_to(ROOT)),
                               "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                               "check": check})


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def read_vsz(path):
    values = {}
    for node in ast.parse(path.read_text()).body:
        call = node.value if isinstance(node, ast.Expr) else None
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
            continue
        if call.func.id == "ImportString":
            name, value = (ast.literal_eval(arg) for arg in call.args[:2])
            if name.endswith("(numeric)"):
                values[name.split("(")[0]] = [float(token) for token in value.split()]
    return values


def agrees(left, right):
    return len(left) == len(right) and all(
        math.isclose(a, b, rel_tol=2e-9, abs_tol=2e-10) for a, b in zip(left, right)
    )


def match(left, right):
    assert agrees(left, right), (len(left), len(right), left[:2], right[:2])


def column(rows, field, multiplier=1):
    return [float(row[field]) * multiplier for row in rows]


def gather(rows, fields, **criteria):
    selected = [row for row in rows if all(row[k] == v for k, v in criteria.items())]
    return [column(selected, field) for field in fields]


def stepped(values, lo, hi):
    x, y = [lo], [0.0]
    values = sorted(values)
    assert lo <= min(values) and max(values) <= hi
    for index, value in enumerate(values):
        x.extend([value, value])
        y.extend([100*index/len(values), 100*(index+1)/len(values)])
    return x+[hi], y+[100.0]


def series(label, x, y, style=0, markers=False, line=True, ref=False):
    return dict(label=label, x=x, y=y, style=style, markers=markers, line=line, ref=ref)


def guide(x, y, style=1):
    return series("参考线", x, y, style, ref=True)


def pane(title, xname, yname, xlim, ylim, plots, square=False):
    return dict(title=title, xname=xname, yname=yname, xlim=xlim, ylim=ylim,
                plots=plots, square=square)


def early_distribution():
    source = ROOT / "work/research/results/holdout_results.csv"
    native = OLD / "04_numerical_results.vsz"
    old = read_vsz(native)
    rows = read_csv(source)
    result = []
    for i, (label, group) in enumerate([("刚性 R", "R"), ("单轴 S", "S"),
                                        ("复合 H0", "H0"), ("筛选 P", "P")]):
        values, ids = gather(rows, ("peak", "id"), group=group)
        assert ids == list(range(96))
        match(values, old[group])
        result.append(series(label, *stepped(values, 0, 45), i))
    audit(19, [source, native], "4种配置逐项与CSV匹配，各96个总力峰值。")
    return [pane("前期双质量模型｜每种配置 96 个工况", "总反力峰值 / N", "累计工况占比 / %",
                 (0, 45, 5), (0, 100, 20), result)]


def joint_distribution():
    source = ROOT / "work/research_v3/results/holdout.csv"
    native = OLD / "holdout.vsz"
    old = read_vsz(native)
    rows = read_csv(source)
    panels = []
    for metric, title, axis, xlim in [
        ("total_peak", "(a) 总反力峰值", "总反力峰值 / N", (0, 16, 4)),
        ("probe_steady", "(b) 稳定探头力", "稳定探头力 / N", (0, 2.5, 0.5)),
    ]:
        plots = []
        if metric == "probe_steady":
            plots = [guide([value, value], [0, 100]) for value in (0.8, 1.2)]
        for i, (label, key) in enumerate([("P0", "P0"), ("Q", "Q"), ("Q-R", "Q_rigid_probe")]):
            values, ids = gather(rows, (metric, "id"), group=key)
            assert ids == list(range(120))
            match(values, old[metric+key])
            plots.append(series(label, *stepped(values, *xlim[:2]), i))
        panels.append(pane(title, axis, "累计工况占比 / %", xlim, (0, 100, 20), plots))
    audit(20, [source, native], "3种配置、同一批120个工况，两项指标与CSV逐项匹配。")
    return panels


def crossed():
    source = DATA / "四组配对工况.csv"
    native = OLD / "paired.vsz"
    old = read_vsz(native)
    rows = read_csv(source)
    assert len(rows) == 384
    panels = []
    for j, (title, gap) in enumerate([("(a) 名义突出量 1.200 mm", 1.2),
                                       ("(b) 名义突出量 2.522 mm", 2.522)]):
        plots = [guide([-0.6, 0.6], [value, value]) for value in (0.8, 1.2)]
        for i, (key, label) in enumerate([("线性", "线性芯"), ("近恒力", "近恒力芯")]):
            selected = sorted((row for row in rows if round(float(row["gap_mm"]), 3) == gap
                               and row["law"] == key), key=lambda row: int(row["id"]))
            assert column(selected, "id") == list(range(96))
            x, y = column(selected, "gap_error_mm"), column(selected, "steady")
            match(x, old[f"error{2*j+i}"])
            match(y, old[f"force{2*j+i}"])
            assert min(x)>=-.6 and max(x)<=.6 and min(y)>=.2 and max(y)<=1.4
            plots.append(series(label, x, y, i, markers=True, line=False))
        panels.append(pane(title, "安装误差 / mm", "稳定探头力 / N",
                          (-.6, .6, .2), (.2, 1.4, .2), plots))
    audit(22, [source, native], "384条逐次结果均与CSV匹配，按工况编号重排，同误差用于四种组合。")
    return panels


def budgets():
    native = OLD / "10_force_budget.vsz"
    s = read_vsz(native)
    x = s["x"]
    match(s["y0"], [388.8888889 for _ in x])
    match(s["y1"], [(.35*f-.25*1.2-.1)/.0033 for f in x])
    match(s["y2"], [(.35*f-.1)/.0033 for f in x])
    audit(5, [OLD.parent / "charts.py", native], "对原项目约束式的161个评价位置复算。")
    return [pane("探头分流与切向刚度设计边界", "总反力下界 / N", "名义切向刚度 / (N/m)",
                 (3, 8, 1), (100, 900, 200), [
                     series("抗扰下界", x, s["y0"]),
                     series("计入探头分流的上界", x, s["y1"], 1),
                     series("忽略探头分流的上界", x, s["y2"], 2),
                 ])]


def gravity():
    native = REV / "gravity.vsz"
    s = read_vsz(native)
    roll_file = RESEARCH / "gravity/wall_roll_boundary.csv"
    band_file = RESEARCH / "gravity/residual_gravity_band.csv"
    roll = read_csv(roll_file)
    band = read_csv(band_file)
    for v, key in zip(("roll", "gx", "gy", "gnorm"), ("roll_deg", "gravity_ux_N", "gravity_uy_N", "gravity_norm_N")):
        match(s[v], column(roll, key))
    for v, key in zip(("g", "lo", "hi"), ("residual_gravity_N", "lower_N_m", "upper_N_m")):
        match(s[v], column(band, key))
    audit(6, [roll_file, band_file, native], "361个方向与181个残余载荷计算点，逐列与CSV匹配。")
    return [
        pane("(a) 重力分量随安装方向变化", "重力在壁面内的方向 / °", "关节等效重力 / N",
             (0, 360, 90), (-1, 1, .5), [
                 series(label, s["roll"], s[key], i) for i, (label, key) in enumerate(
                     [("x 关节", "gx"), ("y 关节", "gy"), ("载荷范数", "gnorm")])]),
        pane("(b) 残余载荷约束", "补偿后残余重力界 / N", "名义切向刚度 / (N/m)",
             (0, .9, .3), (100, 1000, 300), [
                 guide(s["critx"], s["crity"], 2),
                 series("抗扰与挠度下界", s["g"], s["lo"]),
                 series("壁面保摩擦上界", s["g"], s["hi"], 1),
             ]),
    ]


def tolerance():
    native = OLD / "11_probe_tolerance.vsz"
    s = read_vsz(native)
    bounds = ROOT / "work/research_v3/results/summary.json"
    formula = ROOT / "work/research_v3/coupled.py"
    # Execute only the locally defined pure probe-bound function from the analysis source.
    syntax = ast.parse(formula.read_text()).body
    node = next(node for node in syntax
                if isinstance(node, ast.FunctionDef) and node.name == "probe_bounds")
    parameters = next(node.value for node in syntax if isinstance(node, ast.Assign)
                      and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "A")
    configuration = {item.arg: ast.literal_eval(item.value) for item in parameters.keywords}
    from types import SimpleNamespace
    namespace = {"np": SimpleNamespace(inf=math.inf), "itertools": itertools, "A": configuration}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(formula), "exec"), namespace)
    rebuilt = [namespace["probe_bounds"](k, *json.loads(bounds.read_text())["normal_bounds"])
               for k in s["x"]]
    for i in range(2):
        match(s[f"y{i}"], [r[i]*1000 for r in rebuilt])
    audit(7, [native, bounds, formula], "121个刚度位置与原公差角点算法复算一致。")
    return [pane("公差角点约束下的名义突出量", "探头刚度 / (N/m)", "名义突出量 / mm",
                 (200, 800, 100), (0, 5, 1), [
                     series("突出量下界", s["x"], s["y0"]),
                     series("突出量上界", s["x"], s["y1"], 1),
                     series("名义设计点", [350], [2.522], 0, True, False),
                 ])]


def inertia():
    native = REV / "inertia_comparison.vsz"
    s = read_vsz(native)
    files = [RESEARCH / n for n in ("reflected_inertia.csv", "reflected_inertia_c.csv")]
    for letter, source in zip(("B", "C"), files):
        rows = read_csv(source)
        match(s["r"+letter], column(rows, "retraction_mm"))
        match(s["m"+letter], column(rows, "reflected_mass_kg", 1000))
    matches = []
    records = []
    for source in sorted(RESEARCH.glob("cam_inertia_pilot*.csv")):
        rows = read_csv(source)
        groups = defaultdict(list)
        for row in rows:
            groups[row["configuration"]].append(row)
        detected = [next((v for v in groups.values() if agrees(
                    column(v, "probe_peak"), s[f"peaks{i}"])), None) for i in range(3)]
        if all(detected):
            matches.append(source)
            records = detected
    assert len(matches) == 1, matches
    ids = column(records[0], "id")
    assert all(column(r, "id") == ids for r in records)
    audit(11, [native, *files, *matches], "401个回缩点各两组，36条惯量先导峰值按同工况对齐，逐项匹配。")
    return [
        pane("(a) 凸轮传动反射质量", "探头回缩量 / mm", "回缩方向反射质量 / g",
             (0, 4, 1), (0, 45, 15), [
                 series("B：滚子半径 1.5 mm", s["rB"], s["mB"]),
                 series("C：滚子半径 2.5 mm", s["rC"], s["mC"], 1)]),
        pane("(b) 先导场景｜每种配置 12 个", "共同工况编号", "探头瞬态峰值 / N",
             (0, 96, 16), (0, 6, 2), [
                 series(label, ids, s[f"peaks{i}"], i, True, False) for i, label in enumerate(
                     ("忽略惯量", "B", "C"))]),
    ]


def loss():
    source = RESEARCH / "friction_budget_summary.json"
    native = REV / "force_budget.vsz"
    d = json.loads(source.read_text())
    s = read_vsz(native)
    x = s["slope"]
    tau, length = (d["assumptions"][key] for key in ("force_law_multiplicative_tolerance", "stroke_m"))
    lower, upper = d["assumptions"]["force_window_N"]
    balanced = [(1-tau)*(lower+upper-(1+tau)*k*length)/2-lower for k in x]
    f0 = d["previous_preload_N"]
    fixed = [min((1-tau)*f0-lower, upper-(1+tau)*(f0+k*length)) for k in x]
    match(s["balanced"], balanced)
    match(s["fixed"], fixed)
    y_intercept = d["guide_0p02_example_roller_only_torque_limit_Nmm"]
    x_intercept = d["guide_0p02_example_shaft_only_torque_limit_Nmm"]
    match(s["boundary_y"], [y_intercept*(1-x/x_intercept) for x in s["boundary_x"]])
    audit(12, [source, native], "按原预紧公式及损失系数复算，右图只绘制物理可取的非负扭矩范围。")
    return [
        pane("(a) 恢复力与附加误差预算", "恢复力斜率 / (N/m)", "双向附加误差预算 / N",
             (0, 60, 15), (-.15, .15, .05), [
                 guide([0, 60], [0, 0], 2), series("平衡预紧", x, balanced),
                 series("固定预紧 0.98 N", x, fixed, 1)]),
        pane("(b) 导向阻力取 0.020 N", "凸轮轴轴承损失扭矩 / (N·mm)", "滚子轴承损失扭矩 / (N·mm)",
             (0, .1, .025), (0, .01, .0025), [
                 series("零余量边界", [0, x_intercept], [y_intercept, 0])]),
    ]


def cam():
    source = RESEARCH / "cam_cartridge_c/working_profile.csv"
    native = REV / "cam_c.vsz"
    s = read_vsz(native)
    rows = [r for r in read_csv(source) if -1e-9 <= float(r["retraction_mm"]) <= 4+1e-9]
    for key, field in zip(("pu", "pv", "cu", "cv", "r", "pressure"),
                          ("pitch_u_mm", "pitch_v_mm", "profile_u_mm", "profile_v_mm",
                           "retraction_mm", "pressure_deg")):
        match(s[key], column(rows, field))
    audit(13, [source, native], "401个工作位置的节曲线、补偿轮廓、压力角与同版轮廓CSV匹配。滚子轮廓和构造边沿用具名源图数据。")
    constructs = [guide(s["closureu"], s["closurev"], 2), guide(s["hubu"], s["hubv"], 2)]
    for i in range(3):
        constructs.append(guide(s[f"ru{i}"], s[f"rv{i}"], 2))
        constructs.append(guide(s[f"rayu{i}"], s[f"rayv{i}"], 1))
    return [
        pane("(a) 候选 C 的解析工作轮廓", "凸轮固连坐标 u / mm", "凸轮固连坐标 v / mm",
             (-6, 18, 6), (-6, 18, 6), constructs+[
                 series("补偿工作轮廓", s["cu"], s["cv"]),
                 series("滚子中心轨迹", s["pu"], s["pv"], 1),
                 series("轴心 O", [0], [0], 0, True, False),
             ], square=True),
        pane("(b) 理论压力角", "探头回缩量 / mm", "压力角 / °", (0, 4, 1), (0, 30, 10), [
            series("解析构造", s["r"], s["pressure"]),
            series("整数回缩位置计算值", s["checkr"], s["checka"], 0, True, False),
        ]),
    ]


def energy():
    import io
    import struct
    from zipfile import ZipFile

    source = ROOT / "work/research_v3/results/energy_release.npz"
    native = OLD / "energy.vsz"
    old = read_vsz(native)
    # The two archived arrays are little-endian NumPy v1 float64 vectors.
    def npy_vector(blob):
        assert blob.startswith(b"\x93NUMPY\x01\x00")
        header_size = int.from_bytes(blob[8:10], "little")
        header = ast.literal_eval(blob[10:10+header_size].decode("ascii"))
        assert header["descr"] == "<f8" and len(header["shape"]) == 1
        return list(struct.unpack(f"<{header['shape'][0]}d", blob[10+header_size:]))

    with ZipFile(source) as archive:
        t = npy_vector(archive.read("time.npy"))
        value = [1000*e for e in npy_vector(archive.read("energy.npy"))]
    match(old["x"], t)
    match(old["y0"], value)
    assert max(b-a for a, b in zip(value, value[1:])) < 0
    audit(23, [source, source.with_name("energy_check.json"), native], "2501个时程点与NPZ匹配，逐步能量差为负。绘图展示全部计算轨迹及每0.020 s保存点。")
    return [pane("无外部输入释放｜单次数值算例", "时间 / s", "总机械能 / mJ",
                 (0, .5, .1), (0, 6, 1), [
                     series("计算时程", t, value),
                     series("每 0.020 s 的输出值", t[::100], value[::100], 0, True, False),
                 ])]


def chart(book, table, data_format, number, panel_index, panel, start_column, width):
    axis_font = {"name": "PingFang SC", "size": 12, "color": "#202020"}
    tick_font = {"name": "Arial", "size": 10, "color": "#202020"}
    result = book.add_chart({"type": "scatter", "subtype": "straight_with_markers"})
    hidden = []
    for index, plot in enumerate(panel["plots"]):
        col = start_column+2*index
        label, x, y, style = (plot[key] for key in ("label", "x", "y", "style"))
        assert len(x) == len(y)
        caption = f"图{number:02d}{chr(97+panel_index)} {label}"
        table.write_row(0, col, [caption+" x", caption+" y"], data_format)
        table.write_column(1, col, x)
        table.write_column(1, col+1, y)
        in_gray = "#9A9A9A" if plot["ref"] else GRAY[style]
        marker = {"type": "none"}
        if plot["markers"]:
            marker = {"type": MARKERS[style], "size": 4 if number == 22 else 5 if number == 23 else 6,
                      "border": {"color": in_gray, "width": 0.9},
                      "fill": {"color": in_gray}}
        line = {"color": in_gray, "width": .9 if plot["ref"] else 1.6, "dash_type": DASH[style]}
        if not plot["line"]:
            line = {"none": True}
        if plot["ref"]:
            hidden.append(index)
        result.add_series({"name": label, "categories": [table.name, 1, col, len(x), col],
                           "values": [table.name, 1, col+1, len(y), col+1],
                           "marker": marker, "line": line})
    result.set_title({"name": panel["title"], "name_font": {"name": "PingFang SC", "size": 13, "bold": True}})
    for name, coord, grid in [("x", "xlim", False), ("y", "ylim", not panel["square"])]:
        lo, hi, step = panel[coord]
        options = {"name": panel[name+"name"], "name_font": axis_font, "num_font": tick_font,
                   "min": lo, "max": hi, "major_unit": step, "crossing": "min",
                   "num_format": "0"+("."+"0"*digits if (digits := -Decimal(str(step)).normalize().as_tuple().exponent) > 0 else ""),
                   "label_position": "low", "line": {"color": "#333333", "width": .8},
                   "major_gridlines": {"visible": grid, "line": {"color": "#DADADA", "width": .6}}}
        if name == "x":
            result.set_x_axis(options)
        else:
            result.set_y_axis(options)
    result.set_legend({"position": "bottom", "font": {"name": "PingFang SC", "size": 10}, "delete_series": hidden})
    aspec = {"border": {"color": "#9A9A9A", "width": .65}, "fill": {"color": "#FFFFFF"}}
    if panel["square"]:
        aspec["layout"] = {"x": .235, "y": .105, "width": .465, "height": .465*width/342}
    result.set_plotarea(aspec)
    result.set_chartarea({"border": {"none": True}, "fill": {"color": "#FFFFFF"}})
    result.set_size({"width": width, "height": 342})
    return result, start_column+2*len(panel["plots"])


def main():
    build = {5: budgets, 6: gravity, 7: tolerance, 11: inertia, 12: loss, 13: cam,
             19: early_distribution, 20: joint_distribution, 22: crossed, 23: energy}
    dest = WORK / ("stage" if STAGE else "build")
    dest.mkdir(exist_ok=True)
    book = xlsxwriter.Workbook(dest / "数值图表_可编辑.xlsx")
    book.set_properties({"title": "创新项目申报表｜数值图", "keywords": "项目团队"})
    sheets = {n: book.add_worksheet(f"图{n:02d}") for n in ORDER}
    header = book.add_format({"bold": True, "bg_color": "#F0F0F0"})
    for number in ORDER:
        panels = build[number]()
        page = sheets[number]
        data = book.add_worksheet(f"数据{number:02d}")
        data.set_column(0, 35, 27)
        data.freeze_panes(1, 0)
        data.hide()
        column_index = 0
        for index, panel in enumerate(panels):
            graph, column_index = chart(book, data, header, number, index, panel, column_index,
                                        790 if len(panels) == 1 else 484)
            page.insert_chart(0, (2 if len(panels) == 1 else 10*index), graph)
        page.set_column_pixels(0, 19, 49)
        page.hide_gridlines(2)
        page.set_landscape()
        page.set_paper(9)
        page.set_margins(.14, .14, .14, .14)
        page.center_horizontally()
        page.fit_to_pages(1, 1)
        page.print_area(0, 0, 17, 19)
    book.close()
    (dest/"sources.json").write_text(json.dumps(ledger, ensure_ascii=False, indent=2))
    (dest/"order.json").write_text(json.dumps(ORDER))
    print("已核对图号", ORDER)


if __name__ == "__main__":
    main()

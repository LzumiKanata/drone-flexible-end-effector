from pathlib import Path
import json
import re
import sys
from xml.etree import ElementTree as ET

import cadquery as cq

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
CAD = ROOT / "work/final40/cad"
CAM = ROOT / "work/research_v5/cam_cartridge_c"
NUMBERS = re.compile(r"[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?")


def project(shape, direction):
    return cq.exporters.getSVG(shape, opts={"projectionDir": direction, "showAxes": False,
                                            "showHidden": False, "strokeWidth": .25})


def from_cad(svg, upright=False):
    paths = []
    for path in (n for n in ET.fromstring(svg).iter() if n.tag.split("}")[-1] == "path"):
        data = path.attrib["d"]
        raw = iter(map(float, NUMBERS.findall(data)))
        assert set(re.findall(r"[A-DF-Za-df-z]", data)) <= {"M", "L"}, data[:200]
        points = [(y, x) if upright else (x, -y) for x, y in zip(raw, raw)]
        if len(points) > 1:
            paths.append((points, 'line'))
    assert paths
    return paths


def section():
    cut = json.loads((CAD.parent / "section.json").read_text())
    paths = []
    for name, faces in cut.items():
        for wires in faces:
            if not wires:
                continue
            polygon = [[(x, -y) for x, y in wire] for wire in wires]
            mode = 'outline' if name.startswith(('51','57','58','59','60')) else 'hatch'
            paths.append((polygon, mode))
    paths.append(([(0,-38),(0,-5)], 'center'))
    return paths


def output(number, views, magnifications, gap):
    prepared = []
    for paths, scale in zip(views, magnifications):
        pts = []
        for geometry, mode in paths:
            if mode in ('line','center'):
                pts.extend(geometry)
            else:
                pts.extend(p for wire in geometry for p in wire)
        x1, x2 = min(x for x,y in pts), max(x for x,y in pts)
        y1, y2 = min(y for x,y in pts), max(y for x,y in pts)
        prepared.append((paths, scale, (x1,y1,x2,y2)))
    margin = 4
    height = max(sc*(y2-y1) for _,sc,(x1,y1,x2,y2) in prepared)+2*margin
    width = sum(sc*(x2-x1) for _,sc,(x1,y1,x2,y2) in prepared)+gap*(len(views)-1)+2*margin
    px = 1800
    # Native CAD coordinates are used directly, with view-dependent layout transforms only.
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{px}" height="{round(px*height/width)}" viewBox="0 0 {width} {height}">',
        '<metadata>项目团队</metadata>',
        '<defs><pattern id="cut" width="1.35" height="1.35" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V1.35" stroke="black" stroke-width=".12"/></pattern></defs>']
    left = margin
    for paths, scale, (x1,y1,x2,y2) in prepared:
        top = (height-scale*(y2-y1))/2
        lines.append(f'<g transform="translate({left} {top}) scale({scale}) translate({-x1} {-y1})" stroke="black" fill="none" stroke-width="{.28/scale:.4f}" stroke-linejoin="round">')
        for geometry, mode in paths:
            polygons = [geometry] if mode in ('line','center') else geometry
            points = ' '.join('M '+' L '.join(f'{x:.5f} {y:.5f}' for x,y in polygon)+
                              (' Z' if mode in ('hatch','outline') else '') for polygon in polygons)
            style = {'center':' stroke-width=".12" stroke-dasharray="3 .6 .45 .6"',
                     'hatch':' fill="url(#cut)" fill-rule="evenodd"'}.get(mode,'')
            lines.append(f'<path d="{points}"{style}/>')
        lines.append('</g>')
        left += scale*(x2-x1)+gap
    lines.append('</svg>')
    (WORK/f'图{number:02d}_工程线图.svg').write_text('\n'.join(lines))


front = from_cad((CAD/'front.svg').read_text(), upright=True)
side = from_cad((CAD/'side.svg').read_text(), upright=True)
side = [([(x, -y) for x, y in points], mode) for points, mode in side]
housing = cq.Compound.makeCompound([
    cq.importers.importStep(str(part)).val()
    for part in sorted((CAD/"parts").glob("*.step")) if "coil" not in part.name
])
isometric = from_cad(project(housing, (1,-1,1)))
output(1, [front,side,isometric], [1,1,1], 12)
print("图01",flush=True)
contact = cq.importers.importStep(str(CAD/'ContactHead_V4.step')).val()
underside = from_cad(project(contact,(0,0,-1)))
output(14,[underside,section()],[1,1.75],17)
print("图14",flush=True)
parts = [cq.importers.importStep(str(p)).val() for p in sorted((CAM/'parts').glob('*.step'))
         if not p.name.startswith('03_side_plate_8.8')]
cam = cq.Compound.makeCompound(parts)
# The side plate lies in the XZ plane. Observe along +Y from the removed plate.
head_on = from_cad(project(cam, (0,1,0)), upright=True)
cam_iso = from_cad(project(cam, (1,1,1)))
output(16,[head_on,cam_iso],[1,1],9)
print("图16",flush=True)

from pathlib import Path
import ezdxf
from ezdxf.addons.drawing import RenderContext,Frontend,svg,layout,config

W=Path(__file__).resolve().parent
BASE=W.parent/'revision_comments/figures'
entries={
    'contact_plan':('图09_接触端平面工程图',('接触面平面图','虚线为支撑','几何同源')),
    'section':('图15_探头芯剖视与局部尺寸',('单位：mm；','B为径向包络')),
}
for original,(stem,remove) in entries.items():
    doc=ezdxf.readfile(BASE/f'{original}.dxf')
    space=doc.modelspace()
    for entity in list(space.query('TEXT')):
        if entity.dxf.text.startswith(remove):
            space.delete_entity(entity)
    doc.saveas(W/f'{stem}.dxf')
    backend=svg.SVGBackend()
    cfg=config.Configuration(background_policy=config.BackgroundPolicy.WHITE,
         color_policy=config.ColorPolicy.BLACK,lineweight_policy=config.LineweightPolicy.ABSOLUTE)
    Frontend(RenderContext(doc),backend,config=cfg).draw_layout(space,finalize=True)
    page=layout.Page(0,0,margins=layout.Margins.all(3),max_width=200)
    content=backend.get_string(page,settings=layout.Settings(output_layers=True,max_stroke_width=.56,min_stroke_width=.12))
    (W/f'{stem}.svg').write_text(content.replace('><defs>', '><metadata>项目团队</metadata><defs>',1))

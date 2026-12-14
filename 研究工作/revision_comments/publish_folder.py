"""Publish the reviewed application and a plain USB-ready folder. No archives are created."""
from pathlib import Path
from pypdf import PdfReader,PdfWriter
from shutil import copy2
from xml.etree import ElementTree as ET
import sys,json,csv,hashlib,re
R=Path(__file__).resolve().parent;ROOT=R.parents[1];O=ROOT/'outputs'
sys.path.insert(0,str(R));from content import PAGES
name='创新项目申报书_40页图文修订版';render=R/'render_meeting_final'
assert len(PdfReader(render/(name+'.pdf')).pages)==40
folder=O/'组会材料_桥梁检测末端_2026-12-07'
for sub in ['01_申报书','02_图册与图片/单图PNG','03_可编辑图源/流程与原理','03_可编辑图源/工程图','03_可编辑图源/数据图','03_可编辑图源/MATLAB重绘入口','04_三维模型','05_数据与研究记录']:(folder/sub).mkdir(parents=True,exist_ok=True)
for ext,src in [('.docx',R/(name+'.docx')),('.pdf',render/(name+'.pdf'))]:
 copy2(src,O/'01_申报书'/(name+ext));copy2(src,folder/'01_申报书'/(name+ext))
items=[e for _,es in PAGES for e in es if e[0]=='image'];assert len(items)==21
book=PdfWriter();mapping=[]
for i,e in enumerate(items,1):
 stem=e[1];png=R/'figures'/(stem+'.png');pdf=R/'figures'/(stem+'.pdf')
 if not pdf.exists():pdf=R.parent/'final40/figures'/(stem+'.pdf')
 assert png.exists() and pdf.exists(),stem
 book.append(pdf);copy2(png,folder/'02_图册与图片/单图PNG'/f'图{i:02d}_{stem}.png')
 native='同源Blender/CAD渲染'
 for ext in ['.drawio','.dxf','.vsz']:
  src=R/'figures'/(stem+ext)
  if not src.exists() and ext=='.vsz':src=R.parent/'final40/figures'/(stem+ext)
  if src.exists():
   sub={'.drawio':'流程与原理','.dxf':'工程图','.vsz':'数据图'}[ext];target=folder/'03_可编辑图源'/sub/f'图{i:02d}_{stem}{ext}';copy2(src,target);native=str(target.relative_to(folder))
   if ext=='.drawio':
    tree=ET.parse(target);tree.getroot().set('ownership','项目团队');tree.write(target,encoding='utf-8',xml_declaration=True)
 mapping.append([i,e[2],native,hashlib.sha256(png.read_bytes()).hexdigest()])
bookpath=folder/'02_图册与图片/申报书配图_21幅.pdf'
with bookpath.open('wb') as f:book.write(f)
copy2(bookpath,O/'05_新版图稿/图文修订版_21幅图册.pdf')
with (folder/'03_可编辑图源/图号与源文件对应.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['图号','图注','原生源文件','正文图像源SHA256']);w.writerows(mapping)
mat=folder/'03_可编辑图源/MATLAB重绘入口'
for n in ['revision_figures.m','boundary_traceable.csv','cam_working_profile.csv']:copy2(R/n,mat/n)
(mat/'说明.txt').write_text('当前正式数值图使用Veusz导出。revision_figures.m提供MATLAB重绘入口，读取本目录两个CSV，不添加噪声。当前电脑未安装MATLAB，该脚本未在MATLAB运行，不将其称为正式交付图的已验证图源。\n',encoding='utf-8-sig')
models=[('work/final40/cad/BridgePassiveContact_V4.step','线性末端_总装.step'),('work/final40/cad/ProbeCartridge_V4.step','线性探头芯.step'),('work/research_v5/cam_cartridge_c/PreloadedRollerCamProbe_V5_Candidate.step','凸轮候选C_台架单元.step'),('work/final40/cad/scene_assembly.blend','线性末端_同源渲染.blend'),('work/research_v5/cam_cartridge_c/scene_assembly_paper.blend','凸轮候选C_同源渲染.blend')]
encoded='\\X2\\'+'项目团队'.encode('utf-16-be').hex().upper()+'\\X0\\'
for src,n in models:
 target=folder/'04_三维模型'/n;copy2(ROOT/src,target)
 if target.suffix=='.step':
  s=target.read_text();before=s[s.index('DATA;'):];s=s.replace("('Author')","('"+encoded+"')",1);assert s[s.index('DATA;'):]==before;target.write_text(s)
(folder/'04_三维模型/模型用途.txt').write_text('线性末端总装为84个名义实体的研究模型；线性探头芯用于基准对照。候选C为33实体独立台架研究单元，尚未完成原总装接口适配。模型不作为加工验收图或飞行可行性证明。STEP用于CAD查看与编辑，BLEND用于同源渲染。\n',encoding='utf-8-sig')
for n in ['boundary_traceable.csv','cam_working_profile.csv','chart_traceability.json','cad_drawing_audit.json','support_moment_corners.csv','support_moment_summary.json']:copy2(R/n,folder/'05_数据与研究记录'/n)
for n in ['summary.json','wall_roll_boundary.csv','residual_gravity_band.csv']:copy2(R.parent/'research_v5/gravity'/n,folder/'05_数据与研究记录'/('重力_'+n))
(folder/'00_先读说明.txt').write_text('桥梁壁面检测被动柔顺末端：组会材料\n\n先打开“01_申报书”中的PDF，已核验为40页。Word供后续编辑，换电脑或字体后应重新检查分页。\n\n“02_图册与图片”包含21幅配图的独立图册和高清PNG；“03_可编辑图源”包含黑白灰流程图、DXF工程图、Veusz数据图及MATLAB重绘入口；“04_三维模型”包含STEP与BLEND；“05_数据与研究记录”包含本次修订的对应数值与校核。\n\n所有前期数据均为注明假设的数值研究；台架、探头有效信号及飞行试验为拟实施工作。教师、成员和审批栏目按要求留空。\n\n整文件夹复制到U盘即可，不依赖压缩包或外部链接。\n',encoding='utf-8-sig')
(folder/'组会汇报要点.txt').write_text('组会汇报要点\n\n1. 项目定位：研究无人机桥梁壁面接触检测的被动柔顺机械末端，当前以机构设计、数值分析和台架方案为主。\n2. 拟形成的创新增量：支撑与检测载荷协同、标定后的力律与内部损失预算、计入凸轮传动惯量的瞬态分析。基础恒力与摩擦补偿原理不主张首创。\n3. 已有证据：参数化CAD、四接触平衡、配对场景与独立求解复核；新增广义重力与三足力矩预算。\n4. 必须汇报的不利结果：未补偿竖直壁面超出原保守刚度证书；候选C尚不能直接原位换装；降低反射惯量后初触峰值仍需控制；局部倾角上界不足以保证全部小于1度。\n5. 下一步决策：落实真实探头力窗/峰值、平台接口和材料；优先推进线性基准标定，再决定凸轮候选的接口与加工。所有实物与飞行结果均待验证。\n',encoding='utf-8-sig')
(folder/'05_数据与研究记录/批注修改说明.txt').write_text('对应上一版PDF的七处批注：\n11页：重建载荷分流节点、连接和容量关系；\n19页：重建机械坐标链与接触雅可比映射；\n23页：离散工况改为分组散点，并给出八种输入组合；\n25页：凸轮图增加轴心、滚子位置及等比例坐标；\n29页：剖视图增加剖面线、尺寸界线和径向间隙放大；\n33页：技术路线增加判定节点、失败分支与反馈；\n40页：取消原一主题一页的分页，连续组织正文，收紧末页表格外留白，保留必要签章区域。\n\n另增机械原理图、CAD同源接触面平面图及重力边界图。流程/原理图统一黑白灰。数值图不添加噪声，不将计算位置伪装成实验点。\n',encoding='utf-8-sig')
assert not list(folder.rglob('*.zip'))
result={'folder':str(folder),'pages':40,'figures':21,'file_count_before_mark':sum(p.is_file() for p in folder.rglob('*')),'size_bytes':sum(p.stat().st_size for p in folder.rglob('*') if p.is_file())}
(R/'folder_delivery.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False))

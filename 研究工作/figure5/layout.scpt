using terms from application "Keynote Creator Studio"
on putText(s, v, px, py, ww, hh, fs, fontRGB)
 tell application "Keynote Creator Studio"
  tell s
   set t to make new text item with properties {object text:v, position:{px, py}, width:ww, height:hh}
   set font of object text of t to "PingFang SC"
   set size of object text of t to fs
   set color of object text of t to fontRGB
   set width of t to ww
   set height of t to hh
   set position of t to {px, py}
  end tell
 end tell
end putText
on putImage(s, fp, px, py, ww, hh)
 tell application "Keynote Creator Studio"
  tell s to make new image with properties {file:POSIX file fp, position:{px, py}, width:ww, height:hh}
 end tell
end putImage
on blankPage(d, titleText, subtitleText)
 tell application "Keynote Creator Studio"
  tell d to set s to make new slide with properties {base slide:master slide "空白"}
 end tell
 my putText(s,titleText,45,26,1190,60,32,{5900,11000,16000})
 my putText(s,subtitleText,45,96,1190,60,19,{23000,28000,33000})
 return s
end blankPage
on run argv
 set r to item 1 of argv
 set out to r & "/outputs/05_新版图稿/"
 tell application "Keynote Creator Studio"
  set d to make new document with properties {document theme:theme "基本（白色）", width:1280, height:960}
  delete slide 1 of d
 end tell
 set s to my blankPage(d,"三点支撑承载，中心探头独立伸缩","接触面侧总装与线性探头芯剖切｜设计模型")
 my putImage(s,r & "/work/plate4/contact.png",40,165,610,610)
 my putImage(s,r & "/work/plate4/cutaway.png",730,190,465,465)
 my putText(s,"① 法向弹簧和导向",55,785,300,38,23,{21000,14000,6000})
 my putText(s,"接近时压缩，承担预紧与缓冲",55,824,410,45,18,{14000,20000,25000})
 my putText(s,"② 三个支撑足",420,785,300,38,23,{8000,29000,30000})
 my putText(s,"围绕中心探头，与壁面接触",420,824,300,45,18,{14000,20000,25000})
 my putText(s,"③ 线性探头芯",785,690,350,38,23,{17000,24000,39000})
 my putText(s,"壳体剖开后，可见压簧、杆及活动件。" & return & "探头可相对支撑足单独回缩。",785,737,440,88,20,{14000,20000,25000})
 tell application "Keynote Creator Studio"
  tell s
   make new line with properties {start point:{630, 660}, end point:{345, 628}}
  end tell
 end tell
 my putText(s,"①",410,320,40,40,22,{36000,22000,7000})
 my putText(s,"②",440,575,40,40,22,{7000,31000,30000})
 my putText(s,"中心探头",570,670,180,40,20,{17000,24000,39000})
 my putText(s,"名义突出量 2.522 mm，目标刚度 350 N/m。弹簧与限位环单侧名义间隙约 0.033 mm，需复核制造公差。",50,900,1180,48,17,{27000,23000,19000})
 set s to my blankPage(d,"安装位置变化时，探头力会变化多少？","每种配置使用相同的96个仿真工况，安装误差范围为 ±0.5 mm")
 my putImage(s,out & "A_安装误差与实际探头力.png",67,162,1140,738)
 my putText(s,"每个点对应一个数值场景。两条虚线分别为本轮假设的稳定探头力下限 0.8 N 和上限 1.2 N。",70,906,1150,45,17,{17000,23000,29000})
 set s to my blankPage(d,"探头伸出得较短时，线性芯出现欠载","通过数同时检查力窗口、各足接触、摩擦余量、倾角、峰值及行程；每组96个场景")
 my putImage(s,out & "B_四种配置通过工况数.png",67,162,1140,738)
 my putText(s,"“通过”表示满足当前模型的设定条件。近恒力芯仍出现约4.60 N的瞬态峰值，需用真实探头核定允许值。",70,906,1150,45,17,{17000,23000,29000})
 set s to my blankPage(d,"从任务载荷到样机验证","先确定探头和支撑足分别需要承受多大力，再验证结构与数据")
 my putText(s,"1  确认任务与接口",65,220,340,55,25,{19000,29000,47000})
 my putText(s,"确定检测头、工作力、允许峰值" & return & "测量安装位置及平台可用载荷",65,285,340,90,21,{14000,20000,26000})
 my putText(s,"→",420,265,60,60,34,{22000,27000,32000})
 my putText(s,"2  结构及参数设计",500,220,340,55,25,{36000,22000,7000})
 my putText(s,"分别设计支撑、探头与限位" & return & "核对公差、弹簧行程及装配",500,285,340,90,21,{14000,20000,26000})
 my putText(s,"→",850,265,60,60,34,{22000,27000,32000})
 my putText(s,"3  模型与边界计算",930,220,310,55,25,{26000,19000,40000})
 my putText(s,"冻结配置后做共同工况对照" & return & "检查力、摩擦、接触与行程",930,285,310,100,21,{14000,20000,26000})
 my putText(s,"↓",1060,415,60,60,34,{22000,27000,32000})
 my putText(s,"4  单元与整机标定",930,540,310,55,25,{7000,31000,30000})
 my putText(s,"测弹簧力律、导向摩擦和回差" & return & "同步采集总力与探头独立力",930,605,310,100,21,{14000,20000,26000})
 my putText(s,"←",850,585,60,60,34,{22000,27000,32000})
 my putText(s,"5  同条件台架对照",500,540,340,55,25,{19000,29000,47000})
 my putText(s,"统一速度、姿态、探头与壁面" & return & "记录成功与失败的全部工况",500,605,340,90,21,{14000,20000,26000})
 my putText(s,"←",420,585,60,60,34,{22000,27000,32000})
 my putText(s,"6  修正设计与验收",65,540,340,55,25,{36000,22000,7000})
 my putText(s,"比较预测与实测误差" & return & "给出可用范围及接口要求",65,605,340,90,21,{14000,20000,26000})
 my putText(s,"实测偏离预测时，返回步骤2，复核接触摩擦、导向回差和刚度。当前证据以几何设计及数值研究为主。",65,815,1140,80,21,{17000,23000,29000})
 tell application "Keynote Creator Studio"
  delete slide 1 of d
  save d in POSIX file (out & "结构与结果图版.key")
  export d to POSIX file (out & "结构与结果图版.pdf") as PDF
 end tell
end run
end using terms from

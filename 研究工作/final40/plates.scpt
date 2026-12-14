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
 set f to r & "/work/final40/"
 tell application "Keynote Creator Studio"
  set d to make new document with properties {document theme:theme "基本（白色）", width:1280, height:760}
 end tell
 set s to my blankPage(d,"壁面检测需要缓冲、对准与稳定承载","面向接触检测的机械接口")
 my putImage(s,f & "contact.png",30,150,590,590)
 my putText(s,"接近壁面",720,190,500,48,30,{22000,30000,47000})
 my putText(s,"法向弹簧压缩，缓解初触冲击",720,250,500,70,28,{16000,22000,27000})
 my putText(s,"姿态对准",720,350,500,48,30,{38000,22000,8000})
 my putText(s,"双轴倾转，使三足逐步贴合",720,410,500,70,28,{16000,22000,27000})
 my putText(s,"稳定检测",720,510,500,48,30,{8000,31000,29000})
 my putText(s,"支撑足承载，中心探头独立伸缩",720,570,510,100,28,{16000,22000,27000})
 set s to my blankPage(d,"总力合格，还要检查探头与支撑怎样分担","以下为Q的名义模型稳定值，数值单位为 N")
 my putText(s,"总反力  N ≈ 6.52",350,175,700,70,38,{9000,16000,23000})
 my putText(s,"↙",425,265,90,65,42,{21000,27000,32000})
 my putText(s,"↘",790,265,90,65,42,{21000,27000,32000})
 my putText(s,"三足合力  N − Q ≈ 5.54",75,375,570,65,33,{8000,31000,29000})
 my putText(s,"探头反力  Q ≈ 0.98",715,375,520,65,33,{23000,28000,44000})
 my putText(s,"足端提供摩擦与姿态支撑",75,460,570,80,29,{16000,22000,27000})
 my putText(s,"探头接触力须符合检测窗口",715,460,520,90,29,{16000,22000,27000})
 my putText(s,"摩擦容量  C = μf (N − Q) + μq Q",175,605,1030,60,34,{16000,22000,27000})
 set s to my blankPage(d,"七个坐标连接机械传力与接触状态","模型保留平台法向、末端法向、双切向、双倾转及独立探头运动")
 my putText(s,"平台法向",65,205,350,50,32,{22000,30000,47000})
 my putText(s,"zb",65,275,350,60,34,{22000,30000,47000})
 my putText(s,"→",390,255,70,70,40,{18000,23000,28000})
 my putText(s,"末端法向",500,205,350,50,32,{38000,22000,8000})
 my putText(s,"z",500,275,350,60,34,{38000,22000,8000})
 my putText(s,"→",825,255,70,70,40,{18000,23000,28000})
 my putText(s,"探头法向",930,205,310,50,32,{8000,31000,29000})
 my putText(s,"zp",930,275,310,60,34,{8000,31000,29000})
 my putText(s,"双切向  ux，uy",65,440,570,70,32,{22000,30000,47000})
 my putText(s,"双倾转  ψx，ψy",700,440,550,70,32,{29000,22000,44000})
 my putText(s,"接触速度  vt = u̇ + hψ̇",65,575,1100,70,34,{16000,22000,27000})
 set s to my blankPage(d,"从载荷窗口到可复核的样机试验","结构、模型、标定和对照试验使用同一参数版本")
 my putText(s,"1  确认任务窗口",50,190,350,50,30,{22000,30000,47000})
 my putText(s,"检测头与平台接口" & return & "总力、探头力及峰值",50,260,350,100,27,{16000,22000,27000})
 my putText(s,"→",405,245,60,65,38,{21000,27000,32000})
 my putText(s,"2  结构与公差",485,190,350,50,30,{38000,22000,8000})
 my putText(s,"支撑、探头及限位" & return & "刚度与装配尺寸链",485,260,350,100,27,{16000,22000,27000})
 my putText(s,"→",840,245,60,65,38,{21000,27000,32000})
 my putText(s,"3  计算与边界",920,190,320,50,30,{29000,22000,44000})
 my putText(s,"冻结参数与工况" & return & "检查力、摩擦及行程",920,260,320,110,27,{16000,22000,27000})
 my putText(s,"↓",1045,390,60,65,38,{21000,27000,32000})
 my putText(s,"4  单元标定",920,475,320,50,30,{8000,31000,29000})
 my putText(s,"力律、内摩擦和回差" & return & "总力与探头力同步测量",920,545,320,110,27,{16000,22000,27000})
 my putText(s,"←",840,530,60,65,38,{21000,27000,32000})
 my putText(s,"5  同条件对照",485,475,350,50,30,{22000,30000,47000})
 my putText(s,"统一输入、探头与壁面" & return & "保留失败与边界记录",485,545,350,110,27,{16000,22000,27000})
 my putText(s,"←",405,530,60,65,38,{21000,27000,32000})
 my putText(s,"6  修正与验收",50,475,350,50,30,{38000,22000,8000})
 my putText(s,"用实测参数更新模型" & return & "输出工况图及接口要求",50,545,350,110,27,{16000,22000,27000})
 set s to my blankPage(d,"接触端与探头芯采用可拆换结构","同一CAD版本的接触面侧视图与壳体剖切")
 my putImage(s,f & "contact.png",25,155,595,595)
 my putImage(s,f & "cutaway.png",720,165,500,500)
 my putText(s,"中心探头与三点足环",70,695,560,45,30,{8000,31000,29000})
 my putText(s,"压簧、导向杆与活动件",720,695,520,45,30,{23000,28000,44000})
 set s to my blankPage(d,"探头芯轴向截面与主要参数","截面从STEP实体生成，尺寸单位为 mm")
 my putImage(s,f & "figures/section.png",30,155,700,580)
 my putText(s,"中径 5.400",795,200,430,50,33,{23000,28000,44000})
 my putText(s,"线径 0.460",795,290,430,50,33,{23000,28000,44000})
 my putText(s,"突出量 2.522",795,380,430,50,33,{8000,31000,29000})
 my putText(s,"回缩行程 5.000",795,470,430,50,33,{8000,31000,29000})
 my putText(s,"止挡环单侧间隙" & return & "名义约 0.220",795,565,430,110,30,{38000,22000,8000})
 set s to my blankPage(d,"总装、接触端与探头芯分别建模","统一安装面、足面和探头轴线，便于分模块核对")
 my putImage(s,f & "contact.png",15,175,400,400)
 my putImage(s,f & "figures/head_module.png",440,175,400,400)
 my putImage(s,f & "figures/probe_module.png",850,175,400,400)
 my putText(s,"复合总装",65,630,350,50,32,{22000,30000,47000})
 my putText(s,"三足接触端",480,630,350,50,32,{8000,31000,29000})
 my putText(s,"独立探头芯",900,630,340,50,32,{38000,22000,8000})
 tell application "Keynote Creator Studio"
  delete slide 1 of d
  save d in POSIX file (f & "工程与流程图源.key")
  export d to POSIX file (f & "工程与流程图源.pdf") as PDF
 end tell
end run
end using terms from

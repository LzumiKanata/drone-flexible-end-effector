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
 set rootPath to item 1 of argv
 set outPath to rootPath & "/work/report40_v5/"
 tell application "Keynote Creator Studio"
  open POSIX file (outPath & "工程与流程图源.key")
  delay 1
  set d to front document
  if (name of d does not contain "工程与流程图源") then error "未找到指定工程图册"
  set s to slide 7 of d
  delete every image of s
  delete every text item of s
 end tell
 my putText(s,"线性主方案与近恒力台架单元分别建模",45,26,1190,60,32,{5900,11000,16000})
 my putText(s,"独立视图，尺寸以STEP为准；凸轮单元尚未完成原总装适配",45,96,1190,60,19,{23000,28000,33000})
 my putImage(s,rootPath & "/work/final40/contact.png",15,175,400,400)
 my putImage(s,rootPath & "/work/final40/figures/probe_module.png",440,175,400,400)
 my putImage(s,rootPath & "/work/research_v5/figures/近恒力探头_C_论文透明.png",850,165,400,356)
 my putText(s,"复合末端主方案",55,630,360,50,30,{22000,30000,47000})
 my putText(s,"独立线性芯",480,630,350,50,30,{8000,31000,29000})
 my putText(s,"凸轮台架候选 C",865,630,365,50,30,{38000,22000,8000})
 tell application "Keynote Creator Studio"
  save d
  export d to POSIX file (outPath & "工程与流程图源.pdf") as PDF
 end tell
end run
end using terms from

on run argv
 set sourceFile to POSIX file (item 1 of argv)
 set destFile to POSIX file (item 2 of argv)
 tell application "Numbers Creator Studio"
  set d to open sourceFile
  tell table 1 of sheet 1 of d
   set name to "探头力配对仿真（96组）"
   if column count < 9 then error "导入列不足"
   set row count to 100
   set value of cell "A98" to "最小值"
   set value of cell "A99" to "中位数"
   set value of cell "A100" to "最大值"
   repeat with col in {"B","C","D","E","F","G","H","I"}
    set baseRange to (col as text) & "2:" & col & "97"
    set value of cell ((col as text) & "98") to "=MIN(" & baseRange & ")"
    set value of cell ((col as text) & "99") to "=MEDIAN(" & baseRange & ")"
    set value of cell ((col as text) & "100") to "=MAX(" & baseRange & ")"
   end repeat
   set v to value of cell "B99"
  end tell
  save d in destFile
  return v
 end tell
end run

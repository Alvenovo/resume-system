$c = Get-Content "D:\初面题\resume-system\grep_result.txt" -Raw -Encoding UTF8
if ($c) { Write-Error "FOUND:`n$c" } else { Write-Error "CLEAN: 无个人信息" }

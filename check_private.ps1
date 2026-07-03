cd D:\初面题\resume-system
$files = git ls-files
$search = git grep -in "王文东\|19552261935\|3330859445\|@qq.com\|南京理工\|紫金\|衢州\|共青"
if ($search) {
    Write-Error "WARNING: 发现个人信息！"
    Write-Error $search
} else {
    Write-Error "OK: 无个人信息泄露"
}
Write-Error "--- 仓库文件 ---"
foreach ($f in $files) { Write-Error "  $f" }

param([string]$BackendPath = 'E:\toutiao_backend')
$ErrorActionPreference = 'Stop'
$backend = (Resolve-Path -LiteralPath $BackendPath).Path
$mainPath = Join-Path $backend 'main.py'
$main = [IO.File]::ReadAllText($mainPath)
$files = @('models/history.py', 'schemas/history.py', 'crud/history.py', 'routers/history.py')
foreach ($file in $files) {
    $target = Join-Path $backend $file
    if (Test-Path -LiteralPath $target) {
        throw "目标文件已存在，请先检查，未覆盖任何文件：$target"
    }
}
if ($main -notmatch 'app.include_router\(favorite.router\)') {
    throw '未找到收藏路由挂载位置，请手动合并 main.py。'
}
$backup = "$mainPath.history-$(Get-Date -Format 'yyyyMMddHHmmss').bak"
Copy-Item -LiteralPath $mainPath -Destination $backup
foreach ($file in $files) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $file) -Destination (Join-Path $backend $file)
}
$main = $main.Replace('app.include_router(favorite.router)', "app.include_router(favorite.router)`r`n`r`nfrom routers import history`r`napp.include_router(history.router)")
[IO.File]::WriteAllText($mainPath, $main, [Text.UTF8Encoding]::new($false))
Write-Output "浏览历史模块已安装。main.py 备份：$backup。请重启后端服务。"

$ErrorActionPreference = 'SilentlyContinue'
$PY = 'C:\AI_Project\ComfyUI\venv_prod\Scripts\python.exe'
if (-not (Test-Path $PY)) { $PY = 'python' }
$ADB = 'C:\AI_Project\bin\adb.exe'
$h = '127.0.0.' + '1'
Start-Process -WindowStyle Hidden -FilePath $PY -ArgumentList 'C:\OMNI_GRAPH_2027_PC\omni_graph.py' -WorkingDirectory 'C:\OMNI_GRAPH_2027_PC'
Start-Process -WindowStyle Hidden -FilePath $PY -ArgumentList 'C:\OMNI_GRAPH_2027_PC\auth_sync_gateway.py' -WorkingDirectory 'C:\OMNI_GRAPH_2027_PC'
Start-Process -WindowStyle Hidden -FilePath $PY -ArgumentList 'C:\OMNI_PC_BRIDGE\unified_sync_hub.py' -WorkingDirectory 'C:\OMNI_PC_BRIDGE'
if (Test-Path $ADB) {
    & $ADB start-server | Out-Null
    & $ADB forward --remove-all | Out-Null
    & $ADB forward tcp:5051 tcp:5050 | Out-Null
    & $ADB reverse tcp:11434 tcp:11434 | Out-Null
    & $ADB reverse tcp:5055 tcp:5055 | Out-Null
}
Start-Sleep -Seconds 2
foreach ($p in @(5050, 5055, 5060, 11434)) {
    $code = try { (Invoke-WebRequest -Uri "http://${h}:$p" -TimeoutSec 2 -UseBasicParsing).StatusCode } catch { $_.Exception.Response.StatusCode.value__ }
    Write-Host "Port ${p}: $(if ($code) { 'HTTP ' + $code } else { 'OFFLINE' })" -ForegroundColor Cyan
}
Start-Process "http://${h}:5050"
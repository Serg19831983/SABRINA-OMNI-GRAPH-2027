$ErrorActionPreference='Stop'
Write-Host '[INSTALL] SABRINA OMNI-GRAPH 2027' -ForegroundColor Cyan
Start-Process python 'omni_graph.py'
Start-Sleep 2
Start-Process 'http://127.0.0.1:5050'

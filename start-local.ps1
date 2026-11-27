param([switch]$SkipSetup)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
Set-Location -LiteralPath $root
New-Item -ItemType Directory -Path (Join-Path $root '.runtime') -Force | Out-Null
$env:UV_CACHE_DIR = Join-Path $root '.tools/uv-cache'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $root '.tools/python'
$python = Join-Path $root 'backend/.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) { & (Join-Path $root 'scripts/bootstrap.ps1') }
& $python scripts/init_env.py
& (Join-Path $root 'scripts/start-postgres.ps1')
Push-Location backend
try {
    & $python -m alembic upgrade head
    if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
    & $python -m app.seed
    if ($LASTEXITCODE -ne 0) { throw 'Seed failed' }
} finally { Pop-Location }
if (!(Test-Path frontend/node_modules)) {
    Push-Location frontend
    try { npm.cmd ci --cache ../.tools/npm-cache --offline=false } finally { Pop-Location }
    if ($LASTEXITCODE -ne 0) { throw 'Frontend installation failed' }
}
$backendRunning = $false
try { $backendRunning = (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:8000/api/v1/health -TimeoutSec 3).StatusCode -eq 200 } catch {}
$pids = @{}
if (!$backendRunning) {
    $process = Start-Process -FilePath $python -ArgumentList @('-m','uvicorn','app.main:app','--host','127.0.0.1','--port','8000') -WorkingDirectory (Join-Path $root 'backend') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root '.runtime/backend.log') -RedirectStandardError (Join-Path $root '.runtime/backend-error.log') -PassThru
    $pids.backend = $process.Id
}
$frontendRunning = $false
try { $frontendRunning = (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:5173 -TimeoutSec 3).StatusCode -eq 200 } catch {}
if (!$frontendRunning) {
    $process = Start-Process -FilePath (Get-Command node.exe).Source -ArgumentList @('node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5173','--strictPort') -WorkingDirectory (Join-Path $root 'frontend') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $root '.runtime/frontend.log') -RedirectStandardError (Join-Path $root '.runtime/frontend-error.log') -PassThru
    $pids.frontend = $process.Id
}
if ($pids.Count) { $pids | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $root '.runtime/server-pids.json') }
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    try {
        $backendOk = (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:8000/api/v1/health -TimeoutSec 2).StatusCode -eq 200
        $frontendOk = (Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:5173 -TimeoutSec 2).StatusCode -eq 200
        if ($backendOk -and $frontendOk) { Write-Host 'Coastal Pulse ready: http://localhost:5173 | API: http://localhost:8000/docs'; exit 0 }
    } catch {}
    Start-Sleep -Seconds 1
}
throw 'Readiness failed. Inspect .runtime/*-error.log.'

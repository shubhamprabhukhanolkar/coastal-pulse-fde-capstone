$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
Set-Location -LiteralPath $root
New-Item -ItemType Directory -Force -Path .tools | Out-Null
$env:UV_CACHE_DIR = Join-Path $root '.tools/uv-cache'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $root '.tools/python'
if (!(Get-Command uv -ErrorAction SilentlyContinue)) {
    Invoke-WebRequest 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile .tools/uv.zip
    Expand-Archive -LiteralPath .tools/uv.zip -DestinationPath .tools/uv -Force
    $env:PATH = (Join-Path $root '.tools/uv') + ';' + $env:PATH
}
uv python install 3.12
if ($LASTEXITCODE -ne 0) { throw 'Python installation failed' }
if (!(Get-Command node -ErrorAction SilentlyContinue)) {
    Invoke-WebRequest 'https://nodejs.org/dist/v22.13.1/node-v22.13.1-win-x64.zip' -OutFile .tools/node.zip
    Expand-Archive -LiteralPath .tools/node.zip -DestinationPath .tools/node -Force
    $env:PATH = (Join-Path $root '.tools/node/node-v22.13.1-win-x64') + ';' + $env:PATH
}
if ([int]((node --version).TrimStart('v').Split('.')[0]) -lt 20) { throw 'Node 20 or newer required' }
uv run --no-project --python 3.12 python scripts/init_env.py
Push-Location backend
try { uv sync --frozen } finally { Pop-Location }
if ($LASTEXITCODE -ne 0) { throw 'Backend install failed' }
Push-Location frontend
try { npm.cmd ci --cache ../.tools/npm-cache --offline=false } finally { Pop-Location }
if ($LASTEXITCODE -ne 0) { throw 'Frontend install failed' }
npm.cmd install --prefix .tools/gemini --cache .tools/npm-cache --offline=false @google/gemini-cli
if (!(Test-Path .tools/postgres16/pgsql/bin/postgres.exe) -and !(Get-Command docker -ErrorAction SilentlyContinue)) {
    Invoke-WebRequest 'https://get.enterprisedb.com/postgresql/postgresql-16.6-1-windows-x64-binaries.zip' -OutFile .tools/postgres16.zip
    Expand-Archive -LiteralPath .tools/postgres16.zip -DestinationPath .tools/postgres16 -Force
}
Write-Host 'Local toolchains installed. Run ./start-local.ps1.'

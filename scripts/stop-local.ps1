param([switch]$StopDatabase)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$pidFile = Join-Path $root '.runtime/server-pids.json'
if (Test-Path -LiteralPath $pidFile) {
    $owned = Get-Content -LiteralPath $pidFile -Raw | ConvertFrom-Json
    foreach ($property in $owned.PSObject.Properties) {
        $processInfo = Get-CimInstance Win32_Process -Filter "ProcessId = $($property.Value)" -ErrorAction SilentlyContinue
        if ($processInfo -and ($processInfo.CommandLine -like '*uvicorn app.main:app*' -or $processInfo.CommandLine -like '*vite/bin/vite.js*')) {
            Stop-Process -Id $property.Value
        }
    }
}
if ($StopDatabase) {
    $pgBin = Join-Path $root '.tools/postgres16/pgsql/bin/pg_ctl.exe'
    if (Test-Path -LiteralPath $pgBin) { & $pgBin -D (Join-Path $root '.runtime/pgdata') -m fast -w stop }
}
Write-Host 'Owned local app processes stopped.'

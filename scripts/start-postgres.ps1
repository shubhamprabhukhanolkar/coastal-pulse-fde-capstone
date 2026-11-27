$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$pgBin = Join-Path $root '.tools/postgres16/pgsql/bin'
$pgData = Join-Path $root '.runtime/pgdata'
New-Item -ItemType Directory -Path (Join-Path $root '.runtime') -Force | Out-Null
if (Get-Command docker -ErrorAction SilentlyContinue) {
    docker compose -f (Join-Path $root 'docker-compose.yml') up -d --wait postgres
    if ($LASTEXITCODE -eq 0) { exit 0 }
}
if (!(Test-Path (Join-Path $pgBin 'initdb.exe'))) { throw 'PostgreSQL 16 binaries missing. Run scripts/bootstrap.ps1.' }
if (!(Test-Path (Join-Path $pgData 'PG_VERSION'))) {
    $passwordFile = Join-Path $root '.runtime/pg-password'
    [IO.File]::WriteAllText($passwordFile, 'coastal_dev_pw')
    & (Join-Path $pgBin 'initdb.exe') -D $pgData -U coastal --pwfile=$passwordFile -A scram-sha-256 --encoding=UTF8 --locale=C
    Remove-Item -LiteralPath $passwordFile
    if ($LASTEXITCODE -ne 0) { throw 'initdb failed' }
    Add-Content -LiteralPath (Join-Path $pgData 'postgresql.conf') -Value "`nlisten_addresses = '127.0.0.1'`nport = 5432"
}
& (Join-Path $pgBin 'pg_ctl.exe') -D $pgData status
if ($LASTEXITCODE -ne 0) {
    & (Join-Path $pgBin 'pg_ctl.exe') -D $pgData -l (Join-Path $root '.runtime/postgres.log') -w start
    if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL start failed' }
}
$env:PGPASSWORD = 'coastal_dev_pw'
$exists = & (Join-Path $pgBin 'psql.exe') -U coastal -h 127.0.0.1 -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='coastal_pulse'"
if ($exists -ne '1') {
    & (Join-Path $pgBin 'createdb.exe') -U coastal -h 127.0.0.1 coastal_pulse
    if ($LASTEXITCODE -ne 0) { throw 'Database creation failed' }
}
Remove-Item Env:PGPASSWORD

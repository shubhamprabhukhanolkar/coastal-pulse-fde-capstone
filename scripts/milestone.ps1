param([Parameter(Mandatory=$true)][string]$Message)
$ErrorActionPreference = 'Stop'
git add .
$staged = @(git diff --cached --name-only)
if ($staged | Where-Object { $_ -match '(^|/)\.env($|\.)' -and $_ -notmatch '\.env\.example$' }) { throw 'Secret environment file staged' }
if ($staged | Where-Object { $_ -match 'local_storage/|\.tools/|\.runtime/' }) { throw 'Local runtime data staged' }
git commit -m $Message
if ($LASTEXITCODE -ne 0) { throw 'Commit failed' }
git push origin main
if ($LASTEXITCODE -ne 0) { throw 'Push failed' }

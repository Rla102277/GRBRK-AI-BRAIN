$ErrorActionPreference = 'Stop'
if ((Read-Host 'Install missing GRBRK dependencies and local vaults? [y/N]') -ne 'y') { exit }
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Install Microsoft App Installer (WinGet) first.' }
function Install-Package($id) {
  winget list --id $id --exact --accept-source-agreements | Out-Null
  if ($LASTEXITCODE -ne 0) {
    winget install --id $id --exact --accept-source-agreements --accept-package-agreements
    if ($LASTEXITCODE -ne 0) { throw "Installation failed: $id" }
  }
}
foreach ($id in @('Git.Git','Python.Python.3.12','OpenJS.NodeJS.LTS','Obsidian.Obsidian','Anysphere.Cursor')) { Install-Package $id }
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') + ';' + $env:Path
$repo = Join-Path $HOME 'GRBRK-AI-BRAIN'
$url = 'https://github.com/Rla102277/GRBRK-AI-BRAIN.git'
if (!(Test-Path $repo)) { git clone $url $repo; if ($LASTEXITCODE -ne 0) { throw 'Clone failed' } }
else {
  if ((git -C $repo remote get-url origin) -ne $url) { throw 'Unexpected repository origin' }
  if (git -C $repo status --porcelain) { throw 'Existing checkout has local changes' }
  git -C $repo pull --ff-only origin main
  if ($LASTEXITCODE -ne 0) { throw 'Update failed' }
}
py -3.12 (Join-Path $repo 'bootstrap.py')
if ($LASTEXITCODE -ne 0) { throw 'Bootstrap failed' }
Write-Host 'Open Brain\Personal and Brain\Enterprise separately in Obsidian and Cursor. ADO setup is manual.'

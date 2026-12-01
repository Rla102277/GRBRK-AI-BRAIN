# GRBRK AI Brain: one-step Windows installer.
# Installs only what's missing (asks first), gets the repo, then runs scripts\install.py,
# which sets up the Brain, migrates old settings, optionally installs the skills' MCP servers,
# verifies everything and writes Brain\INSTALL-REPORT.md. Safe to run again.
$ErrorActionPreference = 'Stop'
$Repo = if ($env:GRBRK_REPO) { $env:GRBRK_REPO } else { Join-Path $HOME 'Code\GRBRK-AI-BRAIN' }
$Url = 'https://github.com/Rla102277/GRBRK-AI-BRAIN.git'

Write-Host 'GRBRK AI Brain: installs missing tools, the Brain vaults and (optionally) the skills.'
Write-Host 'Nothing is deleted. Your vaults are backed up first.'
if ((Read-Host 'Continue? [y/N]') -ne 'y') { exit }
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { throw 'Install Microsoft App Installer (WinGet) first.' }

function Install-IfMissing($id, $command, $question) {
  if ($command -and (Get-Command $command -ErrorAction SilentlyContinue)) { return }
  winget list --id $id --exact --accept-source-agreements | Out-Null
  if ($LASTEXITCODE -eq 0) { return }
  if ((Read-Host "$question [y/N]") -ne 'y') { return }
  winget install --id $id --exact --accept-source-agreements --accept-package-agreements
  if ($LASTEXITCODE -ne 0) { throw "Installation failed: $id" }
}
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') + ';' + $env:Path
}

Install-IfMissing 'Git.Git' 'git' 'Git is missing. Install it?'
$pyOk = $false
if (Get-Command py -ErrorAction SilentlyContinue) {
  py -3 -c "import sqlite3,sys; sqlite3.connect(':memory:').execute('create virtual table t using fts5(b)'); sys.exit(0 if sys.version_info>=(3,11) else 1)" 2>$null
  $pyOk = ($LASTEXITCODE -eq 0)
}
if (-not $pyOk) { Install-IfMissing 'Python.Python.3.12' $null 'Python 3.11+ is missing. Install Python 3.12?' }
Install-IfMissing 'OpenJS.NodeJS.LTS' 'node' 'Node.js is needed for the skills. Install it?'
Install-IfMissing 'Obsidian.Obsidian' $null 'Obsidian is missing. Install it?'
Install-IfMissing 'Anysphere.Cursor' $null 'Cursor is missing. Install it?'
Refresh-Path

if (Test-Path (Join-Path $Repo '.git')) {
  $origin = (git -C $Repo remote get-url origin)
  if (($origin -replace '\.git$','') -ne ($Url -replace '\.git$','')) { throw "$Repo points at $origin, not GRBRK. Set GRBRK_REPO to another folder." }
  if (-not (git -C $Repo status --porcelain)) { git -C $Repo pull --ff-only --quiet origin main }
  else { Write-Host "Note: $Repo has local changes; using it as is." }
} else {
  New-Item -ItemType Directory -Force -Path (Split-Path $Repo) | Out-Null
  git clone --quiet $Url $Repo
  if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
}

py -3 (Join-Path $Repo 'scripts\install.py') @args
if ($LASTEXITCODE -ne 0) { Write-Host 'Some checks failed. See Brain\INSTALL-REPORT.md.' }
Write-Host 'Open Brain\Personal and Brain\Enterprise separately in Obsidian and in Cursor, then restart Cursor.'

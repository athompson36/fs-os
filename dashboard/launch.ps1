# Flyover Studio OS — Dashboard Launcher (Windows PowerShell)
$ErrorActionPreference = "Stop"

$Dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$Venv = Join-Path $Dir ".venv"
$Port = if ($env:FS_OS_PORT) { $env:FS_OS_PORT } else { "5050" }

if (-not (Test-Path $Venv)) {
  Write-Host "Creating virtual environment..."
  py -m venv $Venv
}

& (Join-Path $Venv "Scripts\Activate.ps1")
pip install -q -r (Join-Path $Dir "requirements.txt")

Start-Job -ScriptBlock {
  param($Url)
  Start-Sleep -Seconds 2
  Start-Process $Url
} -ArgumentList "http://127.0.0.1:$Port" | Out-Null

python (Join-Path $Dir "app.py")

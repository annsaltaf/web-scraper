$ErrorActionPreference = 'Stop'

<#
.SYNOPSIS
  Launch the demo web app quickly.

.EXAMPLE
  .\run.ps1          # runs on port 8000
  .\run.ps1 8001     # runs on port 8001 (positional)
  .\run.ps1 -Port 9000 -NoInstall -SkipBrowser
#>

param(
  [Parameter(Position=0)]
  [Alias('P')]
  [int]$Port = 8000,

  [Parameter(Position=1)]
  [switch]$NoInstall,

  [Parameter(Position=2)]
  [switch]$SkipBrowser
)

function Ensure-Venv {
  if (-not (Test-Path ".venv/Scripts/python.exe")) {
    Write-Host "Creating virtual environment (.venv)..."
    python -m venv .venv
  }
}

function Ensure-Requirements {
  param([string]$PyPath)
  Write-Host "Installing Python dependencies (if needed)..."
  & $PyPath -m pip install -r requirements.txt | Write-Host
}

function Ensure-Playwright {
  param([string]$PyPath)
  if (Test-Path ".playwright-installed") {
    return
  }
  Write-Host "Installing Playwright Chromium browser (one-time)..."
  & $PyPath -m playwright install chromium
  Set-Content -Path ".playwright-installed" -Value (Get-Date).ToString()
}

function Stop-Port {
  param([int]$Port)
  try {
    $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($conn) {
      $pid = $conn.OwningProcess
      if ($pid) {
        Write-Host "Stopping existing process on port $Port (PID $pid)..."
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 300
      }
    }
  } catch {
    $line = netstat -ano | Select-String ":$Port" | Select-Object -First 1
    if ($line) {
      $parts = $line.ToString().Trim() -split "\s+"
      $pid = $parts[-1]
      if ($pid) {
        Write-Host "Stopping existing process on port $Port (PID $pid)..."
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 300
      }
    }
  }
}

# Move to repo root (directory of this script)
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

Ensure-Venv
$py = Join-Path $root ".venv/Scripts/python.exe"

if (-not $NoInstall) {
  Ensure-Requirements -PyPath $py
  Ensure-Playwright -PyPath $py
}

Stop-Port -Port $Port

if (-not $SkipBrowser) {
  Start-Process "http://127.0.0.1:$Port"
}

Write-Host "Starting app on http://127.0.0.1:$Port (Ctrl+C to stop)..."
$env:PORT = $Port
& $py app.py

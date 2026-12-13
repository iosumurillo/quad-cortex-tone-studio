# Install lexasoft123/qc-mcp into a local virtual environment (Windows)
$ErrorActionPreference = "Stop"
$InstallDir = Join-Path $env:USERPROFILE ".gemini\tools\qc-mcp"

if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Force -Path (Split-Path $InstallDir) | Out-Null
    git clone --depth 1 https://github.com/lexasoft123/qc-mcp $InstallDir
}
Set-Location $InstallDir
if (-not (Test-Path ".venv")) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -e .
Write-Host "qc-mcp installed at $InstallDir\.venv\Scripts\qc-mcp.exe" -ForegroundColor Green

# Start the CO-Vision alert server (with the Telegram bot) and the ngrok HTTPS tunnel.
# Usage, from the repo root:  .\scripts\start-demo.ps1
# Needs NGROK_DOMAIN in .env (your free static domain from dashboard.ngrok.com/domains).

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$envFile = Join-Path $root ".env"
if (-not (Test-Path $envFile)) { throw ".env not found. Copy .env.example to .env and fill it in." }

$domain = (Get-Content $envFile | Where-Object { $_ -match '^\s*NGROK_DOMAIN\s*=' } | Select-Object -First 1) -replace '^\s*NGROK_DOMAIN\s*=\s*', ''
# Accept "my-team.ngrok-free.app" as well as "https://my-team.ngrok-free.app/".
$domain = ($domain.Trim() -replace '^https?://', '') -replace '/+$', ''
if (-not $domain) { throw "Set NGROK_DOMAIN in .env (for example my-team.ngrok-free.app)." }

$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) { throw "No .venv. Run: python -m venv .venv; .venv\Scripts\pip install -r requirements.txt" }

# The page and push links must use the public HTTPS address.
$env:PUBLIC_URL = "https://$domain"

Write-Host "Starting alert server on http://localhost:8000 ..."
$server = Start-Process -FilePath $python -ArgumentList "-m", "uvicorn", "web.server:app", "--port", "8000" `
    -WorkingDirectory $root -PassThru

Start-Sleep -Seconds 3
if ($server.HasExited) { throw "Alert server failed to start. Run it by hand to see the error: $python -m uvicorn web.server:app --port 8000" }

Write-Host "Public address: https://$domain  (Ctrl+C stops the tunnel and the server)"
try {
    ngrok http --url=$domain 8000
}
finally {
    if (-not $server.HasExited) { Stop-Process -Id $server.Id }
}

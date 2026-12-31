$root = $PSScriptRoot
Set-Location $root

# Model configuration
$env:LLM_PROVIDER = "ollama"
$env:LLM_MODEL = "gemma3:4b"
$env:LLM_BASE_URL = "http://127.0.0.1:11434"
$env:LLM_TIMEOUT = "180"

# Backend configuration
$env:RAG_BASE_URL = "http://127.0.0.1:8001"
$env:CHECKPOINT_BACKEND = "memory"

# Frontend configuration
$env:VITE_API_BASE_URL = "http://127.0.0.1:8000/api/v1"

# Check required ports
foreach ($port in @(8000, 8001, 5173)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        Write-Host "Port $port is already in use." -ForegroundColor Red
        Write-Host "Close the old service before running this script."
        exit
    }
}

# Check Ollama
try {
    Invoke-RestMethod "http://127.0.0.1:11434/api/tags" -TimeoutSec 5 | Out-Null
}
catch {
    Write-Host "Please start Ollama first." -ForegroundColor Red
    exit
}

# Start RAG
Start-Process powershell.exe -WorkingDirectory $root -ArgumentList '-NoExit', '-Command', '.\.venv\Scripts\python.exe -m uvicorn rag_service.api:app --host 127.0.0.1 --port 8001'

Start-Sleep -Seconds 5

# Start Backend
Start-Process powershell.exe -WorkingDirectory $root -ArgumentList '-NoExit', '-Command', '.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000'

Start-Sleep -Seconds 5

# Start Frontend
Start-Process powershell.exe -WorkingDirectory "$root\frontend" -ArgumentList '-NoExit', '-Command', 'npm.cmd run dev'

Write-Host "Animus startup initiated." -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173"
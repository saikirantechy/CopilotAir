# Start the local Meera voice demo.
# STT: browser Web Speech API. Rasa REST: port 5006. TTS: local Qwen3-TTS on 8001. UI: 7860.
# This does not touch an Inspector server already running on port 5005.

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

# Load project secrets into this process without printing them.
if (Test-Path (Join-Path $root '.env')) {
    Get-Content (Join-Path $root '.env') | ForEach-Object {
        if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') {
            $k = $Matches[1]
            $v = $Matches[2].Trim().Trim('"').Trim("'")
            Set-Item -Path "Env:$k" -Value $v
        }
    }
}

$env:RASA_REST_URL = 'http://127.0.0.1:5006/webhooks/rest/webhook'
$env:PYTHONIOENCODING = 'utf-8'

function Start-IfPortFree {
    param([int]$Port, [string]$FilePath, [string[]]$Arguments)
    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($listener) {
        Write-Host "Port $Port already in use; leaving existing process alone."
        return
    }
    Start-Process -FilePath $FilePath -ArgumentList $Arguments -WorkingDirectory $root -WindowStyle Hidden | Out-Null
    Write-Host "Started $FilePath on port $Port"
}

Start-IfPortFree 5006 (Join-Path $root '.venv\Scripts\rasa.exe') @('run','--enable-api','--port','5006','--cors','*')
Start-IfPortFree 8001 (Join-Path $root '..\.venv-qwen-tts\Scripts\python.exe') @('-m','voice.tts_server')
Start-IfPortFree 7860 (Join-Path $root '.venv\Scripts\python.exe') @('-m','voice.demo_server')

Write-Host ''
Write-Host 'Meera voice demo: http://127.0.0.1:7860'
Write-Host 'Rasa REST:        http://127.0.0.1:5006'
Write-Host 'Qwen TTS health:  http://127.0.0.1:8001/health'
Write-Host ''
Write-Host 'Wait for TTS health to report model_loaded=true, then open the demo URL.'

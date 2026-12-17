# Stop only the local voice-demo processes started by start_voice_demo.ps1.
# Uses graceful Stop-Process (no -Force). Does not touch port 5005 Inspector.

foreach ($port in @(7860, 8001, 5006)) {
    $listeners = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if (-not $listeners) {
        Write-Host "Port $port already free."
        continue
    }
    foreach ($pid in ($listeners.OwningProcess | Select-Object -Unique)) {
        $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
        if ($proc) {
            Stop-Process -Id $pid -ErrorAction Stop
            Write-Host "Stopped port $port process $pid ($($proc.ProcessName))."
        }
    }
}

Start-Sleep -Seconds 2
foreach ($port in @(7860, 8001, 5006)) {
    $still = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if ($still) {
        Write-Host "WARNING: port $port still in use."
    } else {
        Write-Host "Port $port free."
    }
}

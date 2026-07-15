param(
    [switch]$KillExisting,
    [int]$Port = 8000,
    [string]$HostAddress = "127.0.0.1"
)

$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Split-Path -Parent $scriptDir
$pythonPath = Join-Path $backendDir ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonPath)) {
    Write-Error "No se encontro el entorno virtual en: $pythonPath"
}

$netstatLines = netstat -ano | Select-String ":$Port"
$listenLine = $netstatLines | Where-Object { $_.Line -match "LISTENING" } | Select-Object -First 1

if ($listenLine) {
    $parts = ($listenLine.Line -split "\s+") | Where-Object { $_ }
    $processId = [int]$parts[-1]

    if ($KillExisting) {
        try {
            $process = Get-Process -Id $processId -ErrorAction Stop
            Write-Host "Cerrando proceso $($process.ProcessName) (PID $processId) que ocupa el puerto $Port..."
            Stop-Process -Id $processId -Force
            Start-Sleep -Seconds 1
        } catch {
            Write-Error "No fue posible cerrar el proceso con PID $processId que ocupa el puerto $Port. $_"
        }
    } else {
        Write-Host "El puerto $Port ya esta ocupado por el PID $processId." -ForegroundColor Yellow
        Write-Host "Cierra ese proceso manualmente o vuelve a ejecutar este script con -KillExisting." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Cierre manual sugerido:" -ForegroundColor Cyan
        Write-Host "  netstat -ano | findstr :$Port"
        Write-Host "  Stop-Process -Id $processId -Force"
        exit 1
    }
}

Set-Location $backendDir

Write-Host "Iniciando backend local desde $backendDir" -ForegroundColor Green
Write-Host "Python: $pythonPath" -ForegroundColor Green
Write-Host "URL: http://$HostAddress`:$Port" -ForegroundColor Green
Write-Host ""

& $pythonPath -m uvicorn app.main:app --host $HostAddress --port $Port --reload

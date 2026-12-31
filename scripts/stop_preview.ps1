$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$pidFile = Join-Path $projectRoot ".preview-pids"
if (-not (Test-Path -LiteralPath $pidFile)) {
    Write-Output "No preview process file found."
    exit 0
}
$ids = Get-Content -LiteralPath $pidFile
foreach ($value in $ids) {
    $processId = 0
    if (-not [int]::TryParse($value.Trim(), [ref]$processId)) { continue }
    $process = Get-CimInstance Win32_Process -Filter "ProcessId=$processId" -ErrorAction SilentlyContinue
    if ($null -eq $process) { continue }
    $command = [string]$process.CommandLine
    $isTunnel = $command.Contains((Join-Path $projectRoot ".cache\cloudflared\cloudflared.exe"))
    $isServer = $command.Contains($projectRoot) -and $command.Contains("uvicorn app.main:app") -and $command.Contains("8765")
    if ($isTunnel -or $isServer) {
        Stop-Process -Id $processId -ErrorAction SilentlyContinue
        Write-Output "Stopped preview process $processId."
    } else {
        Write-Output "Skipped process $processId because it no longer matches the preview."
    }
}

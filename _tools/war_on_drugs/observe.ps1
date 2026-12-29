# Start one disposable, memory-gated CWIC observer and collect only its logs.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet(1949,1980)][int]$Year,
    [Parameter(Mandatory)][string]$Profile,
    [string]$GameDirectory=$env:HOI4_DIR,
    [string]$Python='python',
    [int]$WaitMinutes=60,
    [int]$RunMinutes=75,
    [double]$MinimumFreeGiB=24
)
$ErrorActionPreference='Stop'
$game=Join-Path $GameDirectory 'hoi4.exe'
if (!(Test-Path -LiteralPath $game)) { throw 'Set HOI4_DIR to the game installation.' }
if (Test-Path -LiteralPath $Profile) { throw 'Use a new observer profile directory.' }
$Profile=[IO.Path]::GetFullPath($Profile)
$gameArgs=& $Python -B (Join-Path $PSScriptRoot 'native_probe.py') $Profile $Year
if ($LASTEXITCODE -ne 0) { throw 'Could not generate the observer overlay.' }
$heartbeat=Join-Path $Profile 'memory-check.txt'
$gameLog=Join-Path $Profile 'logs/game.log'
$errors=Join-Path $Profile 'logs/error.log'
$deadline=(Get-Date).AddMinutes($WaitMinutes)
function Measure-ObserverMemory {
    param([switch]$Preflight)
    $mem=Get-CimInstance Win32_OperatingSystem
    $virtual=$mem.FreeVirtualMemory / 1MB
    $physical=$mem.FreePhysicalMemory / 1MB
    $line='{0:s} free commit {1:F2} GiB, free physical {2:F2} GiB' -f (Get-Date),$virtual,$physical
    $reserve = 0.0
    if ($Preflight) {
        # A second observer loading CWIC may still be far below its peak.
        foreach ($other in @(Get-Process -Name hoi4 -ErrorAction SilentlyContinue)) {
            if (!$other.HasExited) {
                $reserve += [Math]::Max(0.0, $MinimumFreeGiB - $other.PrivateMemorySize64 / 1GB)
            }
        }
        $line += ', reserved for other loads {0:F2} GiB' -f $reserve
    }
    Add-Content -LiteralPath $heartbeat -Value $line
    return [Math]::Min($virtual,$physical) - $reserve
}
while ((Measure-ObserverMemory -Preflight) -lt $MinimumFreeGiB) {
    if ((Get-Date) -gt $deadline) { throw "Insufficient memory for $Year. No game launched." }
    Start-Sleep -Seconds 10
}
$instance=Start-Process -FilePath $game -WorkingDirectory $GameDirectory -ArgumentList ($gameArgs+' -force_text_save -width=1280 -height=720') -WindowStyle Hidden -PassThru
$instance.Id | Set-Content -LiteralPath (Join-Path $Profile 'own_pid.txt')
Write-Output "Launched $Year as PID $($instance.Id) with profile $Profile"
$deadline=(Get-Date).AddMinutes($RunMinutes)
$reason='game exited'
try {
    while (!$instance.HasExited) {
        if ((Measure-ObserverMemory) -lt 2.3) { $reason='memory pressure'; break }
        if ((Get-Date) -gt $deadline) { $reason='timeout'; break }
        if (Test-Path -LiteralPath $gameLog) {
            $signals=@(Select-String -LiteralPath $gameLog -SimpleMatch 'CWIC_WOD|' | ForEach-Object Line)
            if (($signals -match 'CWIC_WOD\|END') -and ($signals -match 'CWIC_WOD\|MONTH\|')) {
                $reason='complete'
                break
            }
        }
        Start-Sleep -Seconds 5
    }
}
finally {
    $record=Get-CimInstance Win32_Process -Filter "ProcessId=$($instance.Id)"
    if (!$instance.HasExited -and $record -and $record.Name -eq 'hoi4.exe' -and
        $record.CommandLine.Contains('-userdir='+$Profile.Replace('\','/'))) {
        Stop-Process -InputObject $instance
        [void]$instance.WaitForExit(60000)
    }
    Add-Content -LiteralPath $heartbeat -Value "Ended $Year with $reason"
}
$signals
$diagnostics=@()
if (Test-Path -LiteralPath $errors) {
    $diagnostics=@(Select-String -LiteralPath $errors -Pattern 'cwic_drug|cwicdrugs|wod_')
    $diagnostics | Select-Object -First 10 | ForEach-Object Line
}
if ($reason -ne 'complete' -or $diagnostics.Count -or
    @($signals -match 'CWIC_WOD\|PASS\|').Count -ne 12 -or
    ($signals -match '\|FAIL\|') -or !($signals -match "CWIC_WOD\|MONTH\|PASS\|$Year\|")) {
    throw "Probe $Year ended with $reason and $($diagnostics.Count) relevant log entries. Inspect $Profile."
}
Write-Output "Passed $Year including the monthly historical decision."

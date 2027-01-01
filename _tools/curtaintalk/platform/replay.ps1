# Run a new, isolated campaign and reload its June autosave.
param(
  [Parameter(Mandatory=$true)][string]$GameDirectory,
  [Parameter(Mandatory=$true)][string]$OutputDirectory,
  [int]$TimeoutMinutes = 45
)
$ErrorActionPreference = 'Stop'
$game = (Resolve-Path -LiteralPath $GameDirectory).Path
$root = [IO.Path]::GetFullPath($OutputDirectory)
if (Test-Path -LiteralPath $root) { throw 'Select an unused output directory' }
$exe = Join-Path $game 'hoi4.exe'
if (!(Test-Path -LiteralPath $exe)) { throw 'Missing hoi4.exe' }

function Invoke-HyperCurtainSession([string]$phase,[string]$source) {
  $target = Join-Path $root $phase
  $setup = @((Join-Path $PSScriptRoot 'profile.js'), $target)
  $audit = @('-B',(Join-Path $PSScriptRoot 'audit.py'),$target)
  $options = @(('"-userdir=' + $target.Replace('\','/') + '"'),'-hands_off','-start_speed=5','-force_text_save','-noaudio','-skipintro','-windowed','-width=1280','-height=720')
  if ($phase -eq 'reload') {
    $options += '-continuelastsave'
    $setup += $source
    $audit += '--reload'
  } else { $options += '-start_tag=USA' }
  node @setup
  if ($LASTEXITCODE) { throw 'Failed to create the native profile' }
  if ($phase -eq 'reload') {
    $copy = Join-Path $target 'save games/HC-June.hoi4'
    if ((Get-FileHash -LiteralPath $copy).Hash -ne (Get-FileHash -LiteralPath $source).Hash) {
      throw 'Save copy differs'
    }
  }
  $run = Start-Process -FilePath $exe -WorkingDirectory $game -ArgumentList $options -WindowStyle Hidden -PassThru
  $deadline = (Get-Date).AddMinutes($TimeoutMinutes)
  $log = Join-Path $target 'logs/game.log'
  $save = Join-Path $target 'save games/autosave.hoi4'
  try {
    while (!$run.HasExited -and (Get-Date) -lt $deadline) {
      if ((Test-Path -LiteralPath $log) -and (Select-String -LiteralPath $log -SimpleMatch -Pattern "HCQA|END|$phase|" -Quiet)) {
        if ($phase -eq 'reload') { break }
        if (Test-Path -LiteralPath $save) {
          $info=Get-Item -LiteralPath $save
          if ($info.Length -gt 1000000 -and ((Get-Date) - $info.LastWriteTime).TotalSeconds -gt 4) { break }
        }
      }
      Start-Sleep -Seconds 3
    }
  } finally {
    if (!$run.HasExited) { Stop-Process -InputObject $run -Force; $run.WaitForExit() }
  }
  python @audit
  if ($LASTEXITCODE) { throw "Inspect $target for $phase failures" }
}
Invoke-HyperCurtainSession 'fresh' ''
Invoke-HyperCurtainSession 'reload' (Join-Path $root 'fresh/save games/autosave.hoi4')

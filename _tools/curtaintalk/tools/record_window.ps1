# Records a region of the screen while steps are sent to a running Hearts of Iron IV window,
# so the moment a window opens and everything after it is on film.
# Windows PowerShell 5.1. Needs ffmpeg on the path and _tools/gui_preview/hoi4ctl.ps1.
#
#   powershell -File record_window.ps1 -GamePid 1234 -Out run.mkv -Region 925,348,980,500 `
#     -Steps "click:1968,361" -Seconds 9
#
# -Region is in screen pixels (x,y,w,h). -Before runs ahead of the recording (for example to
# hide the window first); -Steps runs one second into it. The picture is lossless, 60 a second.
param(
  [Parameter(Mandatory)][int]$GamePid,
  [Parameter(Mandatory)][string]$Out,
  [Parameter(Mandatory)][string]$Region,
  [string]$Before = '',
  [string]$Steps = '',
  [double]$Seconds = 8,
  [int]$Fps = 60
)
$ctl = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) 'gui_preview\hoi4ctl.ps1'
$x, $y, $w, $h = $Region -split ','
if ($Before) { & $ctl -Do run -GamePid $GamePid -Text $Before }
if (Test-Path -LiteralPath $Out) { Remove-Item -LiteralPath $Out }
$ffArgs = "-v error -y -f gdigrab -framerate $Fps -draw_mouse 0 -offset_x $x -offset_y $y -video_size ${w}x$h -i desktop -t $Seconds -r $Fps -fps_mode cfr -c:v ffv1 `"$Out`""
$film = Start-Process -FilePath ffmpeg -ArgumentList $ffArgs -WindowStyle Hidden -PassThru
Start-Sleep -Milliseconds 1000
if ($Steps) { & $ctl -Do run -GamePid $GamePid -Text $Steps }
$film.WaitForExit()
if (Test-Path -LiteralPath $Out) { 'recorded {0} ({1:N1} MB)' -f $Out, ((Get-Item -LiteralPath $Out).Length / 1MB) } else { 'no recording was written' }

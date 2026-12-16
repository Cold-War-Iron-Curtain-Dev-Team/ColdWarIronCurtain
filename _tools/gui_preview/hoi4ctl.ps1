# Small remote control for a running Hearts of Iron IV window: status, capture,
# click, key, type. Input is only sent while hoi4 is the foreground window.
param(
  [string]$Do = 'status',
  [string]$Out, [double]$Scale = 0.5,
  [int]$X, [int]$Y, [int]$W = 0, [int]$H = 0,
  [string]$Text, [int]$Vk = 0, [int]$Wheel = 0, [int]$Repeat = 1,
  [int]$GamePid = 0
)
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class U32 {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int data, UIntPtr extra);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint code, uint type);
  [DllImport("user32.dll")] public static extern short VkKeyScan(char ch);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
'@
# -GamePid names the one game to control. Without it, a second running game makes the choice
# unsafe (input could reach the wrong window), so nothing is done.
$running = @(Get-Process hoi4 -ErrorAction SilentlyContinue)
if ($GamePid -gt 0) {
  $game = $running | Where-Object Id -eq $GamePid | Select-Object -First 1
  if (-not $game) { "REFUSED: no hoi4 process has id $GamePid"; return }
} elseif ($running.Count -gt 1) {
  "REFUSED: $($running.Count) hoi4 processes are running ($(($running | ForEach-Object Id) -join ', ')); name one with -GamePid"; return
} else {
  $game = $running | Select-Object -First 1
}
function Test-Front {
  if (-not $game) { return $false }
  $fg = [U32]::GetForegroundWindow(); $procId = 0
  [void][U32]::GetWindowThreadProcessId($fg, [ref]$procId)
  return ($procId -eq $game.Id)
}
function Press([int]$vk, [bool]$shift = $false) {
  $sc = [byte][U32]::MapVirtualKey([uint32]$vk, 0)
  if ($shift) { [U32]::keybd_event(0x10, 0x2A, 0, [UIntPtr]::Zero) }
  [U32]::keybd_event([byte]$vk, $sc, 0, [UIntPtr]::Zero)
  Start-Sleep -Milliseconds 35
  [U32]::keybd_event([byte]$vk, $sc, 2, [UIntPtr]::Zero)
  if ($shift) { [U32]::keybd_event(0x10, 0x2A, 2, [UIntPtr]::Zero) }
  Start-Sleep -Milliseconds 35
}
function Get-Front {
  # make hoi4 the foreground window; true when it is
  if (-not $game) { return $false }
  if (Test-Front) { return $true }
  [void][U32]::ShowWindow($game.MainWindowHandle, 9)
  [U32]::keybd_event(0x12, 0x38, 0, [UIntPtr]::Zero); [U32]::keybd_event(0x12, 0x38, 2, [UIntPtr]::Zero)
  [void][U32]::SetForegroundWindow($game.MainWindowHandle)
  Start-Sleep -Milliseconds 500
  return (Test-Front)
}
function Save-Shot([string]$path, [double]$scale, [int]$rx, [int]$ry, [int]$rw, [int]$rh) {
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  if ($rw -le 0) { $rx = 0; $ry = 0; $rw = $b.Width; $rh = $b.Height }
  $bmp = New-Object System.Drawing.Bitmap $rw, $rh
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($rx, $ry, 0, 0, (New-Object System.Drawing.Size $rw, $rh)); $g.Dispose()
  if ($scale -ne 1.0) {
    $small = New-Object System.Drawing.Bitmap ([int]($rw * $scale)), ([int]($rh * $scale))
    $g2 = [System.Drawing.Graphics]::FromImage($small); $g2.InterpolationMode = 'HighQualityBicubic'
    $g2.DrawImage($bmp, 0, 0, $small.Width, $small.Height); $g2.Dispose(); $bmp.Dispose(); $bmp = $small
  }
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
}
switch ($Do) {
  'run' {
    # -Text "step|step|...": click:x,y  key:vk[,count]  type:text  sleep:ms  wheel:x,y,delta,count
    #                        cap:path[,scale]  capr:path,x,y,w,h  (every input step re-takes focus first)
    #                        need:x,y,r,g,b[,tolerance]  pix:x,y
    # need stops the whole run unless the screen pixel has that colour. Put one before every
    # type: step that is meant for the console: typed into the game instead, the letters are
    # hotkeys, the space unpauses and the digits set the speed. pix prints a pixel's colour.
    function Get-Pixel([int]$px, [int]$py) {
      $one = New-Object System.Drawing.Bitmap 1, 1
      $gg = [System.Drawing.Graphics]::FromImage($one)
      $gg.CopyFromScreen($px, $py, 0, 0, (New-Object System.Drawing.Size 1, 1)); $gg.Dispose()
      $c = $one.GetPixel(0, 0); $one.Dispose()
      return $c
    }
    foreach ($step in ($Text -split '\|')) {
      $name, $arg = $step.Trim() -split ':', 2
      $a = @(if ($arg) { $arg -split ',' })
      switch ($name) {
        'sleep' { Start-Sleep -Milliseconds ([int]$a[0]) }
        'pix'   { $c = Get-Pixel ([int]$a[0]) ([int]$a[1]); "pixel $($a[0]),$($a[1]) = $($c.R),$($c.G),$($c.B)" }
        'need'  {
          $c = Get-Pixel ([int]$a[0]) ([int]$a[1]); $tol = if ($a.Count -gt 5) { [int]$a[5] } else { 24 }
          if ([Math]::Abs($c.R - [int]$a[2]) -gt $tol -or [Math]::Abs($c.G - [int]$a[3]) -gt $tol -or [Math]::Abs($c.B - [int]$a[4]) -gt $tol) {
            "STOPPED at '$step': pixel is $($c.R),$($c.G),$($c.B)"; return
          }
        }
        'cap'   { Save-Shot ($a[0]) ($(if ($a.Count -gt 1) { [double]$a[1] } else { 0.5 })) 0 0 0 0; "saved $($a[0])" }
        'capr'  { Save-Shot ($a[0]) 1.0 ([int]$a[1]) ([int]$a[2]) ([int]$a[3]) ([int]$a[4]); "saved $($a[0])" }
        default {
          if (-not (Get-Front)) { "STOPPED at '$step': could not bring hoi4 to the front"; return }
          switch ($name) {
            'click' { [void][U32]::SetCursorPos([int]$a[0], [int]$a[1]); Start-Sleep -Milliseconds 150; [U32]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 70; [U32]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero); "clicked $($a[0]),$($a[1])" }
            'move'  { [void][U32]::SetCursorPos([int]$a[0], [int]$a[1]) }
            'drag'  {
              [void][U32]::SetCursorPos([int]$a[0], [int]$a[1]); Start-Sleep -Milliseconds 200
              [U32]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 150
              for ($i = 1; $i -le 12; $i++) {
                $nx = [int]$a[0] + (([int]$a[2] - [int]$a[0]) * $i / 12); $ny = [int]$a[1] + (([int]$a[3] - [int]$a[1]) * $i / 12)
                [void][U32]::SetCursorPos([int]$nx, [int]$ny); [U32]::mouse_event(1, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 50
              }
              Start-Sleep -Milliseconds 150; [U32]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero); "dragged to $($a[2]),$($a[3])"
            }
            'key'   { $n = if ($a.Count -gt 1) { [int]$a[1] } else { 1 }; for ($i = 0; $i -lt $n; $i++) { Press ([int]$a[0]) } }
            'wheel' { [void][U32]::SetCursorPos([int]$a[0], [int]$a[1]); Start-Sleep -Milliseconds 150; for ($i = 0; $i -lt [int]$a[3]; $i++) { [U32]::mouse_event(0x0800, 0, 0, [int]$a[2], [UIntPtr]::Zero); Start-Sleep -Milliseconds 90 } }
            'type'  { foreach ($ch in $arg.ToCharArray()) { if (-not (Test-Front)) { "STOPPED: focus lost while typing"; return }; $k = [U32]::VkKeyScan($ch); Press ($k -band 0xFF) (($k -band 0x100) -ne 0) }; "typed $arg" }
          }
        }
      }
    }
  }
  'status' {
    if (-not $game) { 'hoi4 is not running'; break }
    $r = New-Object U32+RECT
    [void][U32]::GetWindowRect($game.MainWindowHandle, [ref]$r)
    'hoi4 pid {0}, title "{1}", responding {2}, window {3},{4} {5}x{6}, foreground {7}, cpu {8:N0}s, mem {9:N0} MB' -f $game.Id, $game.MainWindowTitle, $game.Responding, $r.L, $r.T, ($r.R - $r.L), ($r.B - $r.T), (Test-Front), $game.CPU, ($game.WorkingSet64 / 1MB)
  }
  'focus' {
    if (-not $game) { 'hoi4 is not running'; break }
    [void][U32]::ShowWindow($game.MainWindowHandle, 9)
    [void][U32]::SetForegroundWindow($game.MainWindowHandle)
    Start-Sleep -Milliseconds 400
    "foreground: $(Test-Front)"
  }
  'capture' {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $cx = 0; $cy = 0; $cw = $b.Width; $ch = $b.Height
    if ($W -gt 0 -and $H -gt 0) { $cx = $X; $cy = $Y; $cw = $W; $ch = $H }
    $bmp = New-Object System.Drawing.Bitmap $cw, $ch
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($cx, $cy, 0, 0, (New-Object System.Drawing.Size $cw, $ch))
    $g.Dispose()
    if ($Scale -ne 1.0) {
      $nw = [int]($cw * $Scale); $nh = [int]($ch * $Scale)
      $small = New-Object System.Drawing.Bitmap $nw, $nh
      $g2 = [System.Drawing.Graphics]::FromImage($small)
      $g2.InterpolationMode = 'HighQualityBicubic'
      $g2.DrawImage($bmp, 0, 0, $nw, $nh); $g2.Dispose(); $bmp.Dispose(); $bmp = $small
    }
    $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
    "saved $Out (foreground is hoi4: $(Test-Front))"
  }
  'click' {
    if (-not (Test-Front)) { 'REFUSED: hoi4 is not the foreground window'; break }
    [void][U32]::SetCursorPos($X, $Y); Start-Sleep -Milliseconds 120
    [U32]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60
    [U32]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero)
    "clicked $X,$Y"
  }
  'move' {
    if (-not (Test-Front)) { 'REFUSED: hoi4 is not the foreground window'; break }
    [void][U32]::SetCursorPos($X, $Y); "moved to $X,$Y"
  }
  'wheel' {
    if (-not (Test-Front)) { 'REFUSED: hoi4 is not the foreground window'; break }
    [void][U32]::SetCursorPos($X, $Y); Start-Sleep -Milliseconds 120
    for ($i = 0; $i -lt $Repeat; $i++) { [U32]::mouse_event(0x0800, 0, 0, $Wheel, [UIntPtr]::Zero); Start-Sleep -Milliseconds 80 }
    "wheel $Wheel x$Repeat at $X,$Y"
  }
  'key' {
    if (-not (Test-Front)) { 'REFUSED: hoi4 is not the foreground window'; break }
    for ($i = 0; $i -lt $Repeat; $i++) { Press $Vk }
    "key $Vk x$Repeat"
  }
  'type' {
    if (-not (Test-Front)) { 'REFUSED: hoi4 is not the foreground window'; break }
    foreach ($ch in $Text.ToCharArray()) {
      if (-not (Test-Front)) { 'STOPPED: focus lost while typing'; break }
      $k = [U32]::VkKeyScan($ch)
      Press ($k -band 0xFF) (($k -band 0x100) -ne 0)
    }
    "typed: $Text"
  }
}

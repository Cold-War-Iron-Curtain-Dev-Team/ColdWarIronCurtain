# Draws the pictures the Museum's world-news events show: newspaper "section
# plates", 185 x 460, the shape of the picture slot in this mod's news window.
# The base game's own news pictures are 397 x 153 and, used in that slot, lie
# across the first paragraph of the report.
#
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File make_museum_news_art.ps1 -Out <folder>
#
# Everything is drawn from shapes and system fonts, so there is no source artwork
# to keep. A plate is a stand-in: a photograph of 185 x 460 saved under the same
# file name replaces it with no change to any script. Windows PowerShell 5.1.
param([Parameter(Mandatory = $true)][string]$Out)

Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Out | Out-Null
$W = 185; $H = 460

function Get-Color([int]$a, [int]$r, [int]$gr, [int]$b) { return [System.Drawing.Color]::FromArgb($a, $r, $gr, $b) }
$Ink = Get-Color 255 30 28 26
$Mid = Get-Color 255 132 128 120
$Pale = Get-Color 255 210 206 196
$Paper = Get-Color 255 234 230 219
$White = Get-Color 255 246 243 235

function Get-RoundRect([single]$x, [single]$y, [single]$w, [single]$h, [single]$r) {
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $r * 2
    $p.AddArc($x, $y, $d, $d, 180, 90)
    $p.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $p.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $p.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $p.CloseFigure()
    return $p
}
function Get-Points([double[]]$xy) {
    $pts = New-Object 'System.Drawing.PointF[]' ($xy.Length / 2)
    for ($i = 0; $i -lt $pts.Length; $i++) { $pts[$i] = New-Object System.Drawing.PointF([single]$xy[2 * $i], [single]$xy[2 * $i + 1]) }
    return , $pts
}
# Filled shape with an ink outline. $fill $null leaves it open.
function Add-Box($g, [single]$x, [single]$y, [single]$w, [single]$h, [single]$r, $fill, [single]$line) {
    $p = if ($r -gt 0) { Get-RoundRect $x $y $w $h $r } else { $q = New-Object System.Drawing.Drawing2D.GraphicsPath; $q.AddRectangle((New-Object System.Drawing.RectangleF($x, $y, $w, $h))); $q }
    if ($fill) { $b = New-Object System.Drawing.SolidBrush($fill); $g.FillPath($b, $p); $b.Dispose() }
    if ($line -gt 0) { $pen = New-Object System.Drawing.Pen($Ink, $line); $pen.LineJoin = 'Round'; $g.DrawPath($pen, $p); $pen.Dispose() }
    $p.Dispose()
}
function Add-Poly($g, [double[]]$xy, $fill, [single]$line) {
    $pts = Get-Points $xy
    if ($fill) { $b = New-Object System.Drawing.SolidBrush($fill); $g.FillPolygon($b, $pts); $b.Dispose() }
    if ($line -gt 0) { $pen = New-Object System.Drawing.Pen($Ink, $line); $pen.LineJoin = 'Round'; $g.DrawPolygon($pen, $pts); $pen.Dispose() }
}
function Add-Disc($g, [single]$cx, [single]$cy, [single]$r, $fill, [single]$line) {
    if ($fill) { $b = New-Object System.Drawing.SolidBrush($fill); $g.FillEllipse($b, $cx - $r, $cy - $r, 2 * $r, 2 * $r); $b.Dispose() }
    if ($line -gt 0) { $pen = New-Object System.Drawing.Pen($Ink, $line); $g.DrawEllipse($pen, $cx - $r, $cy - $r, 2 * $r, 2 * $r); $pen.Dispose() }
}
function Add-Line($g, [single]$x1, [single]$y1, [single]$x2, [single]$y2, $color, [single]$width) {
    $pen = New-Object System.Drawing.Pen($color, $width)
    $pen.StartCap = 'Round'; $pen.EndCap = 'Round'
    $g.DrawLine($pen, $x1, $y1, $x2, $y2)
    $pen.Dispose()
}
function Add-Curve($g, [double[]]$xy, $color, [single]$width) {
    $pen = New-Object System.Drawing.Pen($color, $width)
    $pen.StartCap = 'Round'; $pen.EndCap = 'Round'
    $pts = Get-Points $xy
    $g.DrawBezier($pen, $pts[0], $pts[1], $pts[2], $pts[3])
    $pen.Dispose()
}

# ---- the five drawings; each keeps to x 8-177, y 84-338 ----

$Computer = {
    param($g)
    Add-Box $g 30 92 125 104 9 $Pale 3                     # monitor
    Add-Box $g 42 103 101 76 6 $Ink 0                      # screen
    Add-Box $g 50 111 52 36 0 $White 0                     # a window on it
    Add-Box $g 50 111 52 7 0 $Mid 0
    Add-Box $g 80 134 54 37 0 $Pale 0                      # and one in front
    Add-Box $g 80 134 54 7 0 $Mid 0
    Add-Line $g 86 150 126 150 $Mid 2; Add-Line $g 86 157 118 157 $Mid 2; Add-Line $g 86 164 124 164 $Mid 2
    Add-Disc $g 143 188 2.5 $Ink 0                         # power light
    Add-Poly $g @(74, 196, 111, 196, 120, 212, 65, 212) $Mid 2.5      # foot
    Add-Box $g 18 212 149 36 4 $Pale 3                     # system unit
    Add-Line $g 104 230 152 230 $Ink 3                     # disk slot
    Add-Box $g 32 224 12 7 0 $Mid 1.5
    Add-Poly $g @(20, 268, 165, 268, 176, 304, 9, 304) $Pale 3        # keyboard
    foreach ($row in 0..2) {
        $y = 277 + $row * 8; $inset = 6 - $row * 3
        for ($k = 0; $k -lt 12; $k++) { Add-Box $g (22 + $inset + $k * 11.6 - $row * 0.3) $y 8 4.5 0 $Mid 0 }
    }
    Add-Box $g 148 312 22 31 9 $Pale 2.5                   # mouse
    Add-Line $g 159 313 159 325 $Ink 1.5
    Add-Curve $g @(159, 312, 160, 298, 176, 300, 168, 286) $Ink 2
}

$Games = {
    param($g)
    Add-Box $g 26 90 133 108 13 $Pale 3                    # television
    Add-Box $g 38 101 94 84 11 $Ink 0
    # a bat-and-ball game on the screen: two bats, a ball, a broken centre line
    $b = New-Object System.Drawing.SolidBrush($White)
    for ($i = 0; $i -lt 8; $i++) { $g.FillRectangle($b, 83, 108 + $i * 9, 3, 5) }
    $g.FillRectangle($b, 48, 122, 5, 24)
    $g.FillRectangle($b, 117, 146, 5, 24)
    $g.FillRectangle($b, 99, 132, 6, 6)
    $g.FillRectangle($b, 62, 110, 10, 3); $g.FillRectangle($b, 62, 110, 3, 12); $g.FillRectangle($b, 69, 110, 3, 12); $g.FillRectangle($b, 62, 119, 10, 3)
    $g.FillRectangle($b, 104, 110, 3, 12)
    $b.Dispose()
    Add-Disc $g 145 116 5 $Mid 2; Add-Disc $g 145 136 5 $Mid 2
    Add-Line $g 139 158 151 158 $Ink 2; Add-Line $g 139 165 151 165 $Ink 2; Add-Line $g 139 172 151 172 $Ink 2
    Add-Poly $g @(52, 198, 66, 198, 60, 210, 46, 210) $Mid 2
    Add-Poly $g @(119, 198, 133, 198, 139, 210, 125, 210) $Mid 2
    Add-Curve $g @(92, 244, 92, 226, 60, 232, 72, 211) $Ink 2.5        # lead
    Add-Box $g 18 244 149 66 16 $Pale 3                    # controller
    Add-Box $g 40 271 30 11 2 $Ink 0; Add-Box $g 49.5 261.5 11 30 2 $Ink 0      # cross pad
    Add-Disc $g 126 284 9 $Ink 0; Add-Disc $g 148 268 9 $Ink 0
    Add-Box $g 80 286 14 6 3 $Mid 1.5; Add-Box $g 98 286 14 6 3 $Mid 1.5
    Add-Line $g 80 258 112 258 $Mid 2
}

$Chess = {
    param($g)
    for ($r = 0; $r -lt 4; $r++) {                          # the board
        for ($c = 0; $c -lt 5; $c++) {
            $fill = if ((($r + $c) % 2) -eq 0) { $Ink } else { $White }
            Add-Box $g (15 + $c * 31) (214 + $r * 31) 31 31 0 $fill 0
        }
    }
    Add-Box $g 15 214 155 124 0 $null 3
    # a rook standing on it, and its shadow
    $shadow = New-Object System.Drawing.SolidBrush($Mid)
    $g.FillEllipse($shadow, 54, 212, 92, 20)
    $shadow.Dispose()
    Add-Box $g 60 206 64 16 3 $Ink 0
    Add-Poly $g @(68, 206, 116, 206, 109, 138, 75, 138) $Ink 0
    Add-Box $g 66 126 52 13 2 $Ink 0
    Add-Box $g 62 100 60 28 2 $Ink 0
    Add-Box $g 74 92 12 16 0 $Paper 0; Add-Box $g 98 92 12 16 0 $Paper 0
    Add-Line $g 82 150 80 198 $Mid 3
    Add-Line $g 66 213 118 213 $Mid 2
}

$Music = {
    param($g)
    Add-Disc $g 88 214 78 $Ink 0                           # a record
    foreach ($r in 70, 63, 56, 49, 42, 35) { $pen = New-Object System.Drawing.Pen($Mid, 1); $g.DrawEllipse($pen, 88 - $r, 214 - $r, 2 * $r, 2 * $r); $pen.Dispose() }
    $shine = New-Object System.Drawing.Pen((Get-Color 90 246 243 235), 9)
    $g.DrawArc($shine, 30, 156, 116, 116, 200, 50); $g.DrawArc($shine, 30, 156, 116, 116, 20, 50)
    $shine.Dispose()
    Add-Disc $g 88 214 26 $Pale 2
    Add-Line $g 74 206 102 206 $Mid 2; Add-Line $g 78 222 98 222 $Mid 2
    Add-Disc $g 88 214 3.5 $Ink 0
    Add-Disc $g 158 100 11 $Pale 3                         # the arm
    Add-Line $g 158 100 126 176 $Ink 5
    Add-Poly $g @(118, 172, 134, 179, 126, 197, 110, 190) $Mid 2.5
    Add-Line $g 20 318 60 318 $Ink 2; Add-Line $g 116 318 156 318 $Ink 2
}

$Film = {
    param($g)
    Add-Box $g 48 84 89 254 0 $Ink 0                       # a strip of film
    for ($i = 0; $i -lt 16; $i++) { Add-Box $g 53 (90 + $i * 15.6) 8 9 2 $Paper 0; Add-Box $g 124 (90 + $i * 15.6) 8 9 2 $Paper 0 }
    for ($f = 0; $f -lt 4; $f++) {
        $y = 92 + $f * 61
        Add-Box $g 67 $y 51 51 0 $Pale 0
        Add-Box $g 67 ($y + 33) 51 18 0 $Mid 0
        Add-Disc $g (80 + $f * 9) ($y + 16 + $f * 2) 7 $White 0
        Add-Poly $g @(67, ($y + 33), (86 + $f * 4), ($y + 20), 104, ($y + 33)) $Mid 0
    }
    Add-Curve $g @(137, 110, 170, 130, 150, 190, 176, 220) $Ink 3
    Add-Curve $g @(48, 300, 20, 280, 34, 230, 10, 200) $Ink 3
}

function New-Plate([string]$name, [string]$section, [string]$kicker, [scriptblock]$draw, [int]$seed) {
    $bmp = New-Object System.Drawing.Bitmap($W, $H, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'AntiAlias'
    $g.TextRenderingHint = 'AntiAliasGridFit'
    $g.Clear($Paper)
    # screen dots, heavy at the top of the picture and fading down it, as on newsprint
    $rnd = New-Object System.Random($seed)
    for ($row = 0; $row -lt 54; $row++) {
        $y = 78 + $row * 5
        $t = $row / 53.0
        $r = 1.9 * (1 - $t) * (1 - $t) + 0.25
        $dot = New-Object System.Drawing.SolidBrush((Get-Color 110 96 92 84))
        for ($col = 0; $col -lt 38; $col++) {
            $x = 2 + $col * 5 + ($(if ($row % 2) { 2.5 } else { 0 }))
            $g.FillEllipse($dot, [single]($x - $r), [single]($y - $r), [single](2 * $r), [single](2 * $r))
        }
        $dot.Dispose()
    }
    & $draw $g
    # the section name, reversed out of a black band
    $band = New-Object System.Drawing.SolidBrush($Ink)
    $g.FillRectangle($band, 0, 0, $W, 60)
    $band.Dispose()
    $size = 21
    do {
        $font = New-Object System.Drawing.Font('Georgia', $size, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
        $sz = $g.MeasureString($section, $font)
        if ($sz.Width -gt ($W - 10)) { $font.Dispose(); $size-- }
    } while ($sz.Width -gt ($W - 10))
    $wb = New-Object System.Drawing.SolidBrush($White)
    $g.DrawString($section, $font, $wb, ($W - $sz.Width) / 2, 9)
    $font.Dispose()
    $g.TextRenderingHint = 'AntiAlias'      # small italics set unevenly when fitted to the pixel grid
    $small = New-Object System.Drawing.Font('Georgia', 11, [System.Drawing.FontStyle]::Italic, [System.Drawing.GraphicsUnit]::Pixel)
    $ks = $g.MeasureString($kicker, $small)
    $pb = New-Object System.Drawing.SolidBrush($Pale)
    $g.DrawString($kicker, $small, $pb, ($W - $ks.Width) / 2, 38)
    $small.Dispose(); $wb.Dispose(); $pb.Dispose()
    Add-Line $g 0 64 $W 64 $Ink 1.5; Add-Line $g 0 68 $W 68 $Ink 0.8
    # a column of type too small to read, under the picture
    Add-Line $g 12 350 173 350 $Ink 1.2
    $y = 362
    foreach ($para in @(5, 4)) {
        for ($i = 0; $i -lt $para; $i++) {
            $x = if ($i -eq 0) { 22 } else { 12 }
            $end = if ($i -eq $para - 1) { 60 + $rnd.Next(70) } else { 173 - $rnd.Next(6) }
            Add-Line $g $x $y $end $y (Get-Color 170 96 92 84) 2.4
            $y += 9
        }
        $y += 6
    }
    # paper grain
    for ($i = 0; $i -lt 2600; $i++) {
        $c = if ($rnd.Next(2) -eq 0) { Get-Color (6 + $rnd.Next(18)) 60 50 30 } else { Get-Color (6 + $rnd.Next(22)) 255 252 240 }
        $b = New-Object System.Drawing.SolidBrush($c)
        $g.FillRectangle($b, $rnd.Next($W), $rnd.Next($H), 1 + $rnd.Next(2), 1)
        $b.Dispose()
    }
    $g.Dispose()
    $bmp.Save((Join-Path $Out $name), [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Output ("wrote {0}" -f $name)
}

New-Plate 'cwic_museum_news_technology.png' 'TECHNOLOGY' 'from our correspondents' $Computer 1984
New-Plate 'cwic_museum_news_games.png' 'GAMES' 'from our correspondents' $Games 1985
New-Plate 'cwic_museum_news_chess.png' 'CHESS' 'from our correspondents' $Chess 1996
New-Plate 'cwic_museum_news_music.png' 'MUSIC' 'from our correspondents' $Music 1995
New-Plate 'cwic_museum_news_film.png' 'FILM & TELEVISION' 'from our correspondents' $Film 1998

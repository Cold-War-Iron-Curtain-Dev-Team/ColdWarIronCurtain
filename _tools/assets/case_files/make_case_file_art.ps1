# Draws the textures of the MKUltra and Warsaw Pact case-file windows: the open
# folder, the paper sheet a file is typed on, the register row, and the folder tab
# that hangs off the WMD window. Everything is drawn here from shapes and system
# fonts, so there is no source artwork to keep.
#
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File make_case_file_art.ps1 -Out <folder> [-Wear 1.0] [-Photos <folder>]
#
# -Wear sets how old the files look: 0 draws clean board and paper, 1 is the look
# shipped in the mod (scuffed edges, stains, foxing, creases, rust, dust), larger
# values add more of everything. Every mark comes from a fixed seed, so a run with
# the same -Wear gives the same pictures.
#
# -Photos names a folder holding the photographs listed in photos.tsv (beside this
# script: file name, licence and source of each); with it the photograph cards of
# the case-file sheets are drawn too. The photographs are not kept here.
#
# Windows PowerShell 5.1 (System.Drawing). Output is PNG, straight alpha. The sizes
# are fixed by the window layouts and must not change.
param([Parameter(Mandatory = $true)][string]$Out, [double]$Wear = 1.0, [string]$Photos = '')

Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Out | Out-Null
if ($Wear -lt 0) { $Wear = 0 }
$script:WearN = $Wear                      # how many marks
$script:WearA = [Math]::Sqrt($Wear)        # how strong each mark is
$Intersect = [System.Drawing.Drawing2D.CombineMode]::Intersect

function New-Canvas([int]$w, [int]$h) {
    $bmp = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.Clear([System.Drawing.Color]::Transparent)
    return @($bmp, $g)
}

function Get-Color([int]$a, [int]$r, [int]$gr, [int]$b) { return [System.Drawing.Color]::FromArgb($a, $r, $gr, $b) }

# A colour at an alpha that follows -Wear, and a count that follows -Wear.
function Get-Shade($src, [double]$alpha) {
    $a = [int][Math]::Round($alpha * $script:WearA)
    if ($a -lt 0) { $a = 0 }
    if ($a -gt 255) { $a = 255 }
    return [System.Drawing.Color]::FromArgb($a, $src.R, $src.G, $src.B)
}
function Get-Count([double]$n) { return [int][Math]::Round($n * $script:WearN) }
function Get-Point([double]$x, [double]$y) { return New-Object System.Drawing.PointF([single]$x, [single]$y) }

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

# Speckle and fibres, clipped to a region, so flat colour reads as paper or board.
function Add-Grain($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$count, [int]$alpha, [bool]$fibres) {
    $rnd = New-Object System.Random($seed)
    $state = $g.Save()
    $g.SetClip((New-Object System.Drawing.Rectangle($x, $y, $w, $h)), $Intersect)
    for ($i = 0; $i -lt $count; $i++) {
        $px = $x + $rnd.Next($w); $py = $y + $rnd.Next($h)
        $dark = $rnd.Next(2) -eq 0
        $a = 6 + $rnd.Next($alpha)
        $c = if ($dark) { Get-Color $a 60 45 20 } else { Get-Color $a 255 250 235 }
        $b = New-Object System.Drawing.SolidBrush($c)
        if ($fibres -and ($rnd.Next(5) -eq 0)) {
            $pen = New-Object System.Drawing.Pen($c, 1)
            $g.DrawLine($pen, $px, $py, $px + 4 + $rnd.Next(14), $py + $rnd.Next(3) - 1)
            $pen.Dispose()
        } else {
            $g.FillRectangle($b, $px, $py, 1 + $rnd.Next(2), 1 + $rnd.Next(2))
        }
        $b.Dispose()
    }
    $g.Restore($state)
}

# ----------------------------------------------------------------------------
# Wear. Each of these draws over what is there and leaves the clip alone; the
# caller sets the clip to the board or the sheet being aged.
# ----------------------------------------------------------------------------

# A soft-edged patch: the colour at the centre, nothing at the rim.
function Add-Blotch($g, [double]$cx, [double]$cy, [double]$rx, [double]$ry, $color) {
    if ($color.A -lt 1 -or $rx -lt 0.5 -or $ry -lt 0.5) { return }
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $p.AddEllipse([single]($cx - $rx), [single]($cy - $ry), [single](2 * $rx), [single](2 * $ry))
    $br = [System.Drawing.Drawing2D.PathGradientBrush]::new($p)
    $br.CenterColor = $color
    $br.SurroundColors = [System.Drawing.Color[]]@([System.Drawing.Color]::FromArgb(0, $color.R, $color.G, $color.B))
    $g.FillPath($br, $p)
    $br.Dispose(); $p.Dispose()
}

# Uneven tone: large faint patches, two dark for every light one.
function Add-Mottle($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$count, [int]$rMin, [int]$rMax, [int]$aMax, $dark, $light) {
    $rnd = New-Object System.Random($seed)
    $n = Get-Count $count
    for ($i = 0; $i -lt $n; $i++) {
        $cx = $x + $rnd.Next($w); $cy = $y + $rnd.Next($h)
        $rx = $rMin + $rnd.Next($rMax - $rMin); $ry = $rx * (0.45 + $rnd.NextDouble() * 0.9)
        $src = if ($rnd.Next(3) -eq 0) { $light } else { $dark }
        Add-Blotch $g $cx $cy $rx $ry (Get-Shade $src (3 + $rnd.Next($aMax)))
    }
}

# Dirt worked into the edge of a board by years of hands.
function Add-EdgeGrime($g, [single]$x, [single]$y, [single]$w, [single]$h, [single]$r, [int]$depth, [double]$alpha, $src) {
    for ($i = 0; $i -lt $depth; $i++) {
        $f = 1 - $i / $depth
        $c = Get-Shade $src ($alpha * $f * $f)
        if ($c.A -lt 1) { continue }
        $pen = New-Object System.Drawing.Pen($c, 1.5)
        $rr = [Math]::Max(1.0, $r - $i * 0.4)
        $p = Get-RoundRect ($x + $i) ($y + $i) ($w - 2 * $i) ($h - 2 * $i) $rr
        $g.DrawPath($pen, $p)
        $p.Dispose(); $pen.Dispose()
    }
}

# The same along any outline, for a shape that is not one rectangle: the dirt is
# deepest at the line and fades over $depth pixels. The caller clips to the shape.
function Add-PathGrime($g, $path, [int]$depth, [double]$alpha, $src) {
    $steps = [Math]::Max(1, [int]($depth / 2))
    for ($k = 1; $k -le $steps; $k++) {
        $c = Get-Shade $src ($alpha * 1.15 / $steps)
        if ($c.A -lt 1) { continue }
        $pen = New-Object System.Drawing.Pen($c, [single](4 * $k))
        $pen.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
        $g.DrawPath($pen, $path)
        $pen.Dispose()
    }
}

# Marks along one straight edge, most of them near its ends: board rubbed pale
# ($scale 1) or dirt worked in by hands (a larger $scale gives fewer, wider marks).
function Add-EdgeScuffs($g, [double]$x1, [double]$y1, [double]$x2, [double]$y2, [int]$seed, $src, [int]$aMax, [double]$scale = 1) {
    $rnd = New-Object System.Random($seed)
    $horizontal = ($y1 -eq $y2)
    $length = [Math]::Abs($x2 - $x1) + [Math]::Abs($y2 - $y1)
    $n = Get-Count ($length / 6 / $scale)
    for ($i = 0; $i -lt $n; $i++) {
        $t = $rnd.NextDouble()
        if ($rnd.Next(3) -eq 0) {
            $u = $rnd.NextDouble()
            $t = if ($rnd.Next(2) -eq 0) { $u * $u * 0.15 } else { 1 - $u * $u * 0.15 }
        }
        $px = $x1 + ($x2 - $x1) * $t; $py = $y1 + ($y2 - $y1) * $t
        $along = (4 + $rnd.Next(30)) * $scale; $across = (1.5 + $rnd.NextDouble() * 4.5) * $scale
        $c = Get-Shade $src (25 + $rnd.Next($aMax))
        if ($horizontal) { Add-Blotch $g $px $py $along $across $c } else { Add-Blotch $g $px $py $across $along $c }
    }
}

# A corner knocked soft and pale.
function Add-CornerWear($g, [double]$cx, [double]$cy, [int]$seed, $src, [int]$aMax) {
    $rnd = New-Object System.Random($seed)
    $n = Get-Count 9
    for ($i = 0; $i -lt $n; $i++) {
        $r = 4 + $rnd.NextDouble() * 15
        Add-Blotch $g ($cx + $rnd.Next(13) - 6) ($cy + $rnd.Next(13) - 6) $r ($r * (0.6 + $rnd.NextDouble() * 0.7)) (Get-Shade $src (30 + $rnd.Next($aMax)))
    }
}

function Add-Scratches($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$count, $src, [int]$aMax) {
    $rnd = New-Object System.Random($seed)
    $n = Get-Count $count
    for ($i = 0; $i -lt $n; $i++) {
        $px = $x + $rnd.Next($w); $py = $y + $rnd.Next($h)
        $ang = ($rnd.NextDouble() - 0.5) * 1.1
        if ($rnd.Next(5) -eq 0) { $ang += 1.5708 }
        $len = 12 + $rnd.Next(150)
        $pen = New-Object System.Drawing.Pen((Get-Shade $src (8 + $rnd.Next($aMax))), 1)
        $g.DrawLine($pen, [single]$px, [single]$py, [single]($px + $len * [Math]::Cos($ang)), [single]($py + $len * [Math]::Sin($ang)))
        $pen.Dispose()
    }
}

# Specks and lint. With $settle, two in three specks fall toward the bottom of the area.
function Add-Dust($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$count, $src, [int]$aMax, [bool]$settle) {
    $rnd = New-Object System.Random($seed)
    $n = Get-Count $count
    for ($i = 0; $i -lt $n; $i++) {
        $px = $x + $rnd.Next($w)
        $py = if ($settle -and ($rnd.Next(3) -ne 0)) { $y + [int]($h * [Math]::Sqrt($rnd.NextDouble())) } else { $y + $rnd.Next($h) }
        $c = Get-Shade $src (10 + $rnd.Next($aMax))
        $k = $rnd.Next(12)
        if ($k -lt 2) {
            # a mote: larger, soft, a little stronger than a speck
            Add-Blotch $g $px $py (1.5 + $rnd.NextDouble() * 2.4) (1.5 + $rnd.NextDouble() * 2.4) (Get-Shade $src (16 + $rnd.Next([int]($aMax * 0.75) + 1)))
        } elseif ($c.A -gt 0) {
            $b = New-Object System.Drawing.SolidBrush($c)
            $g.FillRectangle($b, $px, $py, 1 + ($k % 2), 1)
            $b.Dispose()
        }
    }
    $m = Get-Count ($count / 70)
    for ($i = 0; $i -lt $m; $i++) {
        $px = $x + $rnd.Next($w); $py = $y + $rnd.Next($h)
        $len = 7 + $rnd.Next(22); $ang = $rnd.NextDouble() * 6.2832
        $ex = $px + $len * [Math]::Cos($ang); $ey = $py + $len * [Math]::Sin($ang)
        $bend = ($rnd.NextDouble() - 0.5) * $len
        $nx = - [Math]::Sin($ang) * $bend; $ny = [Math]::Cos($ang) * $bend
        $pen = New-Object System.Drawing.Pen((Get-Shade $src (35 + $rnd.Next($aMax))), 1)
        $g.DrawBezier($pen, [single]$px, [single]$py, [single]($px + ($ex - $px) * 0.3 + $nx), [single]($py + ($ey - $py) * 0.3 + $ny),
            [single]($px + ($ex - $px) * 0.7 - $nx * 0.6), [single]($py + ($ey - $py) * 0.7 - $ny * 0.6), [single]$ex, [single]$ey)
        $pen.Dispose()
    }
}

# Brown age spots in paper, most of them within $depth of an edge.
function Add-Foxing($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$count, [int]$depth) {
    $rnd = New-Object System.Random($seed)
    $n = Get-Count $count
    for ($i = 0; $i -lt $n; $i++) {
        $px = $x + $rnd.Next($w); $py = $y + $rnd.Next($h)
        if ($rnd.Next(10) -lt 7) {
            $d = $depth * $rnd.NextDouble() * $rnd.NextDouble()
            $side = $rnd.Next(4)
            if ($side -eq 0) { $py = $y + $d } elseif ($side -eq 1) { $py = $y + $h - $d } elseif ($side -eq 2) { $px = $x + $d } else { $px = $x + $w - $d }
        }
        $u = $rnd.NextDouble()
        $r = 1.3 + 6.0 * $u * $u * $u
        $src = Get-Color 255 (138 + $rnd.Next(34)) (92 + $rnd.Next(26)) (40 + $rnd.Next(22))
        Add-Blotch $g $px $py $r ($r * (0.7 + $rnd.NextDouble() * 0.6)) (Get-Shade $src (26 + $rnd.Next(50)))
    }
}

# Paper gone brown from the edges inward.
function Add-Yellowing($g, [single]$x, [single]$y, [single]$w, [single]$h, [single]$depth, [double]$alpha, $src) {
    $c1 = Get-Shade $src $alpha
    if ($c1.A -lt 1) { return }
    $c0 = [System.Drawing.Color]::FromArgb(0, $src.R, $src.G, $src.B)
    # band x, y, w, h, then the gradient line from the edge inward
    $bands = @(
        @($x, $y, $w, $depth, 0, $y, 0, ($y + $depth)),
        @($x, ($y + $h - $depth), $w, $depth, 0, ($y + $h), 0, ($y + $h - $depth)),
        @($x, $y, $depth, $h, $x, 0, ($x + $depth), 0),
        @(($x + $w - $depth), $y, $depth, $h, ($x + $w), 0, ($x + $w - $depth), 0)
    )
    foreach ($b in $bands) {
        $br = [System.Drawing.Drawing2D.LinearGradientBrush]::new((Get-Point $b[4] $b[5]), (Get-Point $b[6] $b[7]), $c1, $c0)
        $br.WrapMode = [System.Drawing.Drawing2D.WrapMode]::TileFlipXY
        $g.FillRectangle($br, [single]$b[0], [single]$b[1], [single]$b[2], [single]$b[3])
        $br.Dispose()
    }
}

# Where water dried: a faint irregular patch with a darker line at its edge.
function Add-TideStain($g, [double]$cx, [double]$cy, [double]$r, [int]$seed, $src, [double]$aFill, [double]$aLine) {
    $rnd = New-Object System.Random($seed)
    $n = 16
    $pts = New-Object 'System.Drawing.PointF[]' $n
    for ($i = 0; $i -lt $n; $i++) {
        $ang = 6.2832 * $i / $n
        $rr = $r * (0.68 + 0.6 * $rnd.NextDouble())
        $pts[$i] = Get-Point ($cx + $rr * [Math]::Cos($ang)) ($cy + $rr * 0.85 * [Math]::Sin($ang))
    }
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $p.AddClosedCurve($pts, [single]0.55)
    $fill = New-Object System.Drawing.SolidBrush((Get-Shade $src $aFill))
    $g.FillPath($fill, $p)
    $fill.Dispose()
    foreach ($step in @(@(10.0, 0.2), @(5.5, 0.42), @(2.4, 0.78))) {
        $pen = New-Object System.Drawing.Pen((Get-Shade $src ($aLine * $step[1])), [single]$step[0])
        $g.DrawPath($pen, $p)
        $pen.Dispose()
    }
    $p.Dispose()
}

# The ring a cup or a tea glass left, broken where it did not touch.
function Add-CupRing($g, [double]$cx, [double]$cy, [double]$r, [int]$seed, $src, [double]$alpha) {
    $rnd = New-Object System.Random($seed)
    $fill = New-Object System.Drawing.SolidBrush((Get-Shade $src ($alpha * 0.1)))
    $g.FillEllipse($fill, [single]($cx - $r), [single]($cy - $r * 0.96), [single](2 * $r), [single](2 * $r * 0.96))
    $fill.Dispose()
    # the second, fainter ring is where it was set down again
    foreach ($ring in @(@(0.0, 1.0, 22), @(7.0, 0.55, 34))) {
        $rr = $r - $ring[0] * 0.5; $ox = $cx + $ring[0]; $oy = $cy - $ring[0] * 0.4
        $ang = $rnd.Next(360); $end = $ang + 360
        while ($ang -lt $end) {
            $sweep = 12 + $rnd.Next(58)
            if ($ang + $sweep -gt $end) { $sweep = $end - $ang }
            if ($rnd.Next(100) -ge $ring[2]) {
                $a = $alpha * $ring[1] * (0.45 + $rnd.NextDouble() * 0.55)
                $soft = New-Object System.Drawing.Pen((Get-Shade $src ($a * 0.33)), 6)
                $hard = New-Object System.Drawing.Pen((Get-Shade $src $a), 1.8)
                $g.DrawArc($soft, [single]($ox - $rr), [single]($oy - $rr * 0.96), [single](2 * $rr), [single](2 * $rr * 0.96), [single]$ang, [single]$sweep)
                $g.DrawArc($hard, [single]($ox - $rr), [single]($oy - $rr * 0.96), [single](2 * $rr), [single](2 * $rr * 0.96), [single]$ang, [single]$sweep)
                $soft.Dispose(); $hard.Dispose()
            }
            $ang += $sweep
        }
    }
}

# A fold in paper: a shadow line, the lit line beside it, a faint band of shade.
function Add-Crease($g, [double]$x1, [double]$y1, [double]$x2, [double]$y2, [int]$seed, [double]$aDark, [double]$aLight) {
    $rnd = New-Object System.Random($seed)
    $n = 26
    $pd = New-Object 'System.Drawing.PointF[]' ($n + 1)
    $pl = New-Object 'System.Drawing.PointF[]' ($n + 1)
    $dx = $x2 - $x1; $dy = $y2 - $y1
    $len = [Math]::Sqrt($dx * $dx + $dy * $dy)
    $nx = - $dy / $len; $ny = $dx / $len
    for ($i = 0; $i -le $n; $i++) {
        $t = $i / $n; $j = ($rnd.NextDouble() - 0.5) * 1.6
        $px = $x1 + $dx * $t + $nx * $j; $py = $y1 + $dy * $t + $ny * $j
        $pd[$i] = Get-Point $px $py
        $pl[$i] = Get-Point ($px + $nx) ($py + $ny)
    }
    $band = New-Object System.Drawing.Pen((Get-Shade (Get-Color 255 70 52 24) ($aDark * 0.22)), 6)
    $dark = New-Object System.Drawing.Pen((Get-Shade (Get-Color 255 70 52 24) $aDark), 1)
    $lite = New-Object System.Drawing.Pen((Get-Shade (Get-Color 255 255 253 244) $aLight), 1)
    $g.DrawLines($band, $pd); $g.DrawLines($dark, $pd); $g.DrawLines($lite, $pl)
    $band.Dispose(); $dark.Dispose(); $lite.Dispose()
}

# Rust that crept into the paper round a piece of steel.
function Add-Rust($g, [double]$cx, [double]$cy, [double]$r, [int]$seed) {
    $rnd = New-Object System.Random($seed)
    Add-Blotch $g $cx ($cy + $r * 0.3) ($r * 1.7) ($r * 1.3) (Get-Shade (Get-Color 255 172 114 52) 40)
    Add-Blotch $g $cx $cy $r ($r * 0.8) (Get-Shade (Get-Color 255 146 78 30) 78)
    $n = Get-Count 12
    for ($i = 0; $i -lt $n; $i++) {
        $s = 0.8 + $rnd.NextDouble() * 1.2
        Add-Blotch $g ($cx + ($rnd.NextDouble() - 0.5) * $r * 3) ($cy + ($rnd.NextDouble() - 0.3) * $r * 2.4) $s $s (Get-Shade (Get-Color 255 120 60 22) (50 + $rnd.Next(45)))
    }
}

# The brown outline a paper clip leaves after years on the top edge of a sheet.
function Add-ClipMark($g, [single]$x, [single]$y, [int]$seed) {
    Add-Blotch $g ($x + 8) ($y + 20) 17 30 (Get-Shade (Get-Color 255 172 114 52) 30)
    $pen = New-Object System.Drawing.Pen((Get-Shade (Get-Color 255 140 76 30) 86), 1.6)
    $outer = Get-RoundRect $x ($y - 8) 16 54 8
    $inner = Get-RoundRect ($x + 4) ($y - 8) 9 40 4.5
    $g.DrawPath($pen, $outer); $g.DrawPath($pen, $inner)
    $outer.Dispose(); $inner.Dispose(); $pen.Dispose()
    Add-Rust $g ($x + 8) ($y + 44) 4 $seed
}

# Print and ink rubbed off: specks and short scores in the colour of what is under it.
function Add-PrintWear($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$count, $ground) {
    $rnd = New-Object System.Random($seed)
    $n = Get-Count $count
    for ($i = 0; $i -lt $n; $i++) {
        $b = New-Object System.Drawing.SolidBrush((Get-Color (110 + $rnd.Next(146)) $ground.R $ground.G $ground.B))
        $g.FillRectangle($b, $x + $rnd.Next($w), $y + $rnd.Next($h), 1 + $rnd.Next(2), 1 + $rnd.Next(2))
        $b.Dispose()
    }
    $m = Get-Count ($count / 45)
    for ($i = 0; $i -lt $m; $i++) {
        $px = $x + $rnd.Next($w); $py = $y + $rnd.Next($h)
        $len = 6 + $rnd.Next(38); $ang = ($rnd.NextDouble() - 0.5) * 1.4
        $pen = New-Object System.Drawing.Pen((Get-Color (120 + $rnd.Next(110)) $ground.R $ground.G $ground.B), 1)
        $g.DrawLine($pen, [single]$px, [single]$py, [single]($px + $len * [Math]::Cos($ang)), [single]($py + $len * [Math]::Sin($ang)))
        $pen.Dispose()
    }
}

# ----------------------------------------------------------------------------
# Paper
# ----------------------------------------------------------------------------

# The outline of a sheet; with $ear its bottom right corner is folded over.
function Get-SheetPath([single]$x, [single]$y, [single]$w, [single]$h, [single]$ear) {
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $pts = [System.Drawing.PointF[]]@(
        (Get-Point $x $y), (Get-Point ($x + $w) $y), (Get-Point ($x + $w) ($y + $h - $ear)),
        (Get-Point ($x + $w - $ear) ($y + $h)), (Get-Point $x ($y + $h)))
    $p.AddPolygon($pts)
    return $p
}

function Add-Sheet($g, [int]$x, [int]$y, [int]$w, [int]$h, $paper, [int]$seed, [int]$ear) {
    $poly = Get-SheetPath $x $y $w $h $ear
    # soft shadow, then the sheet
    for ($i = 6; $i -ge 1; $i--) {
        $st = $g.Save()
        $g.TranslateTransform($i, $i + 1)
        $sb = New-Object System.Drawing.SolidBrush((Get-Color 9 0 0 0))
        $g.FillPath($sb, $poly)
        $sb.Dispose()
        $g.Restore($st)
    }
    $pb = New-Object System.Drawing.SolidBrush($paper)
    $g.FillPath($pb, $poly)
    $pb.Dispose()
    $state = $g.Save()
    $g.SetClip($poly, $Intersect)
    Add-Grain $g $x $y $w $h $seed ([int]($w * $h / 55)) 16 $false
    # edges a little darker, as on old paper
    $edge = New-Object System.Drawing.Pen((Get-Color 60 120 100 60), 1)
    $g.DrawRectangle($edge, $x, $y, $w - 1, $h - 1)
    $edge.Dispose()
    for ($i = 1; $i -le 10; $i++) {
        $ep = New-Object System.Drawing.Pen((Get-Color (12 - $i) 110 90 50), 1)
        $g.DrawRectangle($ep, $x + $i, $y + $i, $w - 1 - 2 * $i, $h - 1 - 2 * $i)
        $ep.Dispose()
    }
    $g.Restore($state)
    $poly.Dispose()
}

# Age on a sheet that is already drawn and printed: uneven tone, browned edges,
# foxing, specks and hairs. Leaves the clip on the sheet for the caller's own
# marks; the caller restores the state this returns.
function Enter-SheetAge($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$seed, [int]$ear) {
    $poly = Get-SheetPath $x $y $w $h $ear
    $state = $g.Save()
    $g.SetClip($poly, $Intersect)
    $poly.Dispose()
    Add-Mottle $g $x $y $w $h ($seed + 11) ([int]($w * $h / 7000)) 20 95 8 (Get-Color 255 150 118 58) (Get-Color 255 255 252 240)
    Add-Yellowing $g $x $y $w $h 100 17 (Get-Color 255 178 138 62)
    Add-Yellowing $g $x $y $w $h 30 24 (Get-Color 255 160 118 52)
    Add-Foxing $g $x $y $w $h ($seed + 12) ([int]($w * $h / 5200)) 130
    Add-Dust $g $x $y $w $h ($seed + 13) ([int]($w * $h / 560)) (Get-Color 255 70 62 50) 36 $false
    return $state
}

# The folded-over corner itself, drawn last so it lies on top of the stains.
function Add-DogEar($g, [int]$x, [int]$y, [int]$w, [int]$h, [int]$ear, $paper) {
    if ($ear -le 0) { return }
    $ax = $x + $w - $ear; $ay = $y + $h          # where the fold meets the bottom edge
    $bx = $x + $w; $by = $y + $h - $ear          # where it meets the right edge
    $poly = Get-SheetPath $x $y $w $h $ear
    $state = $g.Save()
    $g.SetClip($poly, $Intersect)
    for ($i = 5; $i -ge 1; $i--) {
        $sh = New-Object System.Drawing.SolidBrush((Get-Color 11 40 28 10))
        $g.FillPolygon($sh, [System.Drawing.PointF[]]@((Get-Point ($ax - $i) $ay), (Get-Point $bx ($by - $i)), (Get-Point ($ax - $i) ($by - $i))))
        $sh.Dispose()
    }
    $g.Restore($state)
    $poly.Dispose()
    $flap = New-Object System.Drawing.SolidBrush((Get-Color 255 ([Math]::Max(0, $paper.R - 16)) ([Math]::Max(0, $paper.G - 17)) ([Math]::Max(0, $paper.B - 18))))
    $g.FillPolygon($flap, [System.Drawing.PointF[]]@((Get-Point $ax $ay), (Get-Point $bx $by), (Get-Point $ax $by)))
    $flap.Dispose()
    $leg = New-Object System.Drawing.Pen((Get-Color 80 110 90 55), 1)
    $g.DrawLine($leg, [single]$ax, [single]$ay, [single]$ax, [single]$by)
    $g.DrawLine($leg, [single]$ax, [single]$by, [single]$bx, [single]$by)
    $leg.Dispose()
    $fold = New-Object System.Drawing.Pen((Get-Color 120 96 76 44), 1)
    $g.DrawLine($fold, [single]$ax, [single]$ay, [single]$bx, [single]$by)
    $fold.Dispose()
}

# A rubber stamp: framed text, turned. With $ground, the ink did not take everywhere.
function Add-Stamp($g, [string]$text, [single]$cx, [single]$cy, [single]$angle, [single]$size, $ink, [int]$seed, [string]$face, $ground) {
    $state = $g.Save()
    $g.TranslateTransform($cx, $cy)
    $g.RotateTransform($angle)
    $font = New-Object System.Drawing.Font($face, $size, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
    $sz = $g.MeasureString($text, $font)
    $bw = $sz.Width + $size * 0.5; $bh = $sz.Height + $size * 0.15
    $pen = New-Object System.Drawing.Pen($ink, [single]([Math]::Max(2, $size / 9)))
    $g.DrawRectangle($pen, - $bw / 2, - $bh / 2, $bw, $bh)
    $pen2 = New-Object System.Drawing.Pen($ink, 1)
    $g.DrawRectangle($pen2, - $bw / 2 + $size / 6, - $bh / 2 + $size / 6, $bw - $size / 3, $bh - $size / 3)
    $br = New-Object System.Drawing.SolidBrush($ink)
    $g.DrawString($text, $font, $br, - $sz.Width / 2, - $sz.Height / 2 + 1)
    if ($ground) {
        Add-PrintWear $g ([int](- $bw / 2 - 3)) ([int](- $bh / 2 - 3)) ([int]($bw + 6)) ([int]($bh + 6)) $seed ([int]($bw * $bh / 16)) $ground
    }
    $g.Restore($state)
    $font.Dispose(); $pen.Dispose(); $pen2.Dispose(); $br.Dispose()
}

function Add-Text($g, [string]$text, [single]$x, [single]$y, [single]$size, $color, [string]$face, [bool]$bold, [bool]$center) {
    $style = if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }
    $font = New-Object System.Drawing.Font($face, $size, $style, [System.Drawing.GraphicsUnit]::Pixel)
    $br = New-Object System.Drawing.SolidBrush($color)
    if ($center) {
        $sz = $g.MeasureString($text, $font)
        $g.DrawString($text, $font, $br, $x - $sz.Width / 2, $y)
    } else {
        $g.DrawString($text, $font, $br, $x, $y)
    }
    $font.Dispose(); $br.Dispose()
}

function Add-Fastener($g, [single]$cx, [single]$y, [int]$seed) {
    # two-prong file fastener holding the sheets at the top; the steel has begun to rust
    foreach ($dx in @(-58, 58)) { Add-Rust $g ($cx + $dx) ($y + 1) 7 ($seed + $dx) }
    $metal = New-Object System.Drawing.SolidBrush((Get-Color 255 150 150 146))
    $dark = New-Object System.Drawing.Pen((Get-Color 200 70 70 68), 1)
    foreach ($dx in @(-58, 58)) {
        $hole = New-Object System.Drawing.SolidBrush((Get-Color 255 60 50 36))
        $g.FillEllipse($hole, $cx + $dx - 5, $y - 5, 10, 10)
        $hole.Dispose()
    }
    $path = Get-RoundRect ($cx - 70) ($y - 4) 140 8 4
    $g.FillPath($metal, $path); $g.DrawPath($dark, $path)
    $state = $g.Save()
    $g.SetClip($path, $Intersect)
    $rnd = New-Object System.Random($seed)
    $n = Get-Count 16
    for ($i = 0; $i -lt $n; $i++) {
        $s = 1.5 + $rnd.NextDouble() * 3.5
        Add-Blotch $g ($cx - 68 + $rnd.Next(136)) ($y - 3 + $rnd.Next(7)) $s ($s * 0.7) (Get-Shade (Get-Color 255 132 74 34) (60 + $rnd.Next(70)))
    }
    $g.Restore($state)
    $path.Dispose(); $metal.Dispose(); $dark.Dispose()
}

function Save-Png($bmp, $g, [string]$name) {
    $g.Dispose()
    $path = Join-Path $Out $name
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Output ("wrote {0}" -f $name)
}

# ----------------------------------------------------------------------------
# The four textures
# ----------------------------------------------------------------------------

function New-Folder([string]$name, $board, $boardDark, $paper, [int]$seed, [bool]$soviet) {
    $c = New-Canvas 1090 740; $bmp = $c[0]; $g = $c[1]
    $ear = if ($Wear -gt 0) { 20 } else { 0 }
    $bb = New-Object System.Drawing.SolidBrush($board)
    $bd = New-Object System.Drawing.SolidBrush($boardDark)
    # index tab, then the board
    $tab = Get-RoundRect 34 0 300 60 9
    $g.FillPath($bd, $tab)
    $tab2 = Get-RoundRect 36 2 296 58 8
    $g.FillPath($bb, $tab2)
    $back = Get-RoundRect 0 26 1090 714 9
    $g.FillPath($bd, $back)
    $front = Get-RoundRect 2 28 1086 710 8
    $g.FillPath($bb, $front)
    # everything below is kept on the board and the tab, never on the clear area beside the tab
    $outline = New-Object System.Drawing.Drawing2D.GraphicsPath([System.Drawing.Drawing2D.FillMode]::Winding)
    $outline.AddPath($tab2, $false); $outline.AddPath($front, $false)
    $whole = $g.Save()
    $g.SetClip($outline, $Intersect)
    Add-Grain $g 2 28 1086 710 $seed 30000 ($(if ($soviet) { 26 } else { 14 })) $soviet
    Add-Grain $g 38 3 292 25 ($seed + 7) 500 ($(if ($soviet) { 26 } else { 14 })) $soviet
    # the fold between the two halves
    for ($i = 0; $i -lt 14; $i++) {
        $a = [int](46 - [Math]::Abs($i - 7) * 6)
        if ($a -lt 4) { $a = 4 }
        $fp = New-Object System.Drawing.Pen((Get-Color $a 40 28 10), 1)
        $g.DrawLine($fp, 372 + $i, 30, 372 + $i, 736)
        $fp.Dispose()
    }
    $pale = if ($soviet) { Get-Color 255 216 206 186 } else { Get-Color 255 244 228 186 }
    $dirt = if ($soviet) { Get-Color 255 62 52 36 } else { Get-Color 255 104 72 28 }
    if ($soviet) {
        # what is printed on the board of a Soviet folder, and how much of it has rubbed off
        $ink = Get-Color 235 34 30 28
        Add-Text $g 'ДЕЛО №' 731 150 92 $ink 'Times New Roman' $true $true
        $pen = New-Object System.Drawing.Pen($ink, 2)
        $g.DrawLine($pen, 566, 318, 896, 318)
        $g.DrawLine($pen, 516, 370, 946, 370)
        $g.DrawLine($pen, 516, 422, 946, 422)
        $pen.Dispose()
        Add-Text $g 'Начато «___» ____________ 19___ г.' 731 490 22 $ink 'Times New Roman' $false $true
        Add-Text $g 'Окончено «___» ____________ 19___ г.' 731 528 22 $ink 'Times New Roman' $false $true
        Add-Text $g 'На ________ листах' 731 566 22 $ink 'Times New Roman' $false $true
        Add-Text $g 'Хранить  ПОСТОЯННО' 731 632 22 $ink 'Times New Roman' $true $true
        Add-PrintWear $g 500 140 470 530 ($seed + 21) 2600 $board
        Add-Stamp $g 'СОВЕРШЕННО СЕКРЕТНО' 737 92 -3 26 (Get-Color 205 92 52 132) ($seed + 9) 'Arial' $(if ($Wear -gt 0) { $board } else { $null })
    }
    # the board itself: uneven tone, dirt at the edges, scores, water, pale rubbed edges
    Add-Mottle $g 2 28 1086 710 ($seed + 31) 150 30 150 ($(if ($soviet) { 12 } else { 9 })) $dirt $pale
    # the outline of board and tab as one line, so the dirt does not cross the foot of the tab
    $rim = New-Object System.Drawing.Drawing2D.GraphicsPath
    $rim.AddArc(2, 28, 16, 16, 180, 90)
    $rim.AddLine(10, 28, 36, 28)
    $rim.AddArc(36, 2, 16, 16, 180, 90)
    $rim.AddArc(316, 2, 16, 16, 270, 90)
    $rim.AddLine(332, 10, 332, 28)
    $rim.AddArc(1072, 28, 16, 16, 270, 90)
    $rim.AddArc(1072, 722, 16, 16, 0, 90)
    $rim.AddArc(2, 722, 16, 16, 90, 90)
    $rim.CloseFigure()
    Add-PathGrime $g $rim 24 ($(if ($soviet) { 30 } else { 22 })) $dirt
    $rim.Dispose()
    Add-Scratches $g 2 28 1086 710 ($seed + 32) 46 $pale 44
    Add-Scratches $g 2 28 1086 710 ($seed + 33) 20 $dirt 34
    if ($soviet) {
        Add-TideStain $g 1012 694 118 ($seed + 34) $dirt 13 27
        Add-TideStain $g 430 706 62 ($seed + 35) $dirt 10 24
        Add-CupRing $g 962 606 44 ($seed + 36) (Get-Color 255 84 52 22) 52
        Add-Mottle $g 396 600 690 136 ($seed + 37) 26 24 80 14 $pale $pale
    } else {
        # most of a manila folder is under its papers; these show in the margins
        Add-TideStain $g 1072 48 66 ($seed + 34) $dirt 14 26
        Add-TideStain $g 384 724 56 ($seed + 35) $dirt 12 24
    }
    $segments = @(@(2, 28, 36, 28), @(36, 2, 36, 28), @(36, 2, 332, 2), @(332, 2, 332, 28), @(334, 28, 1088, 28),
        @(1088, 28, 1088, 738), @(2, 738, 1088, 738), @(2, 28, 2, 738))
    $k = 0
    foreach ($sg in $segments) {
        Add-EdgeScuffs $g $sg[0] $sg[1] $sg[2] $sg[3] ($seed + 140 + $k) $dirt 32 2.4
        Add-EdgeScuffs $g $sg[0] $sg[1] $sg[2] $sg[3] ($seed + 40 + $k) $pale 120
        $k++
    }
    $k = 0
    foreach ($corner in @(@(2, 738), @(1088, 738), @(1088, 28), @(2, 28), @(36, 2), @(332, 2))) {
        Add-CornerWear $g $corner[0] $corner[1] ($seed + 50 + $k) $pale 110
        $k++
    }
    if ($soviet) {
        # cloth spine of a Soviet board folder, worn grey, with threads coming away
        $cloth = New-Object System.Drawing.SolidBrush((Get-Color 255 58 54 50))
        $g.FillRectangle($cloth, 366, 28, 26, 710)
        $cloth.Dispose()
        Add-Grain $g 366 28 26 710 ($seed + 5) 950 30 $true
        $st = $g.Save()
        $g.SetClip((New-Object System.Drawing.Rectangle(366, 28, 26, 710)), $Intersect)
        Add-Mottle $g 366 28 26 710 ($seed + 61) 46 6 26 44 (Get-Color 255 150 142 128) (Get-Color 255 176 168 150)
        Add-Dust $g 366 28 26 710 ($seed + 62) 900 (Get-Color 255 196 188 170) 60 $false
        $g.Restore($st)
        $rnd = New-Object System.Random($seed + 63)
        $n = Get-Count 44
        for ($i = 0; $i -lt $n; $i++) {
            $ty = 34 + $rnd.Next(698)
            $reach = 2 + $rnd.Next(7)      # not $out: that name is the script's output folder
            $tx = if ($rnd.Next(2) -eq 0) { 366 } else { 392 }
            $dir = if ($tx -eq 366) { -1 } else { 1 }
            $pen = New-Object System.Drawing.Pen((Get-Color (120 + $rnd.Next(110)) 58 54 50), 1)
            $g.DrawLine($pen, [single]$tx, [single]$ty, [single]($tx + $dir * $reach), [single]($ty + $rnd.Next(5) - 2))
            $pen.Dispose()
        }
    } else {
        # the fold of a manila folder, rubbed pale
        Add-Dust $g 369 30 20 706 ($seed + 61) 520 $pale 80 $false
        Add-Scratches $g 366 30 26 706 ($seed + 62) 10 $pale 60
    }
    # left: the register sheet
    Add-Sheet $g 28 62 332 656 $paper ($seed + 1) 0
    $st = Enter-SheetAge $g 28 62 332 656 ($seed + 70) 0
    if ($soviet) {
        Add-TideStain $g 346 96 74 ($seed + 71) (Get-Color 255 150 116 60) 12 30
        Add-Crease $g 300 62 360 128 ($seed + 72) 26 54
    } else {
        Add-TideStain $g 44 704 78 ($seed + 71) (Get-Color 255 150 116 60) 12 30
        Add-Crease $g 28 660 84 718 ($seed + 72) 26 54
    }
    $g.Restore($st)
    Add-Fastener $g 194 80 ($seed + 73)
    # right: what the folder shows before a file is taken out
    if (-not $soviet) {
        # a plain cover sheet with a red border
        $cover = Get-Color 255 244 240 226
        Add-Sheet $g 404 62 654 656 $cover ($seed + 2) $ear
        $red = Get-Color 225 168 28 28
        $hatch = New-Object System.Drawing.Drawing2D.HatchBrush([System.Drawing.Drawing2D.HatchStyle]::WideUpwardDiagonal, $red, $cover)
        $g.FillRectangle($hatch, 422, 80, 618, 20)
        $g.FillRectangle($hatch, 422, 680, 618, 20)
        $g.FillRectangle($hatch, 422, 80, 20, 620)
        $g.FillRectangle($hatch, 1020, 80, 20, 620)
        $hatch.Dispose()
        Add-Text $g 'SECRET' 731 150 96 $red 'Arial Black' $true $true
        $ink = Get-Color 230 40 34 28
        Add-Text $g 'CASE FILE' 731 300 34 $ink 'Courier New' $true $true
        $pen = New-Object System.Drawing.Pen($ink, 1)
        $g.DrawLine($pen, 520, 400, 942, 400)
        $g.DrawLine($pen, 520, 448, 942, 448)
        $pen.Dispose()
        Add-Text $g 'This file may be read only in the room' 731 510 15 $ink 'Courier New' $false $true
        Add-Text $g 'in which it is kept. It may not be copied.' 731 532 15 $ink 'Courier New' $false $true
        Add-Text $g 'Sign the register on return.' 731 554 15 $ink 'Courier New' $false $true
        Add-Text $g 'SECRET' 731 604 44 $red 'Arial Black' $true $true
        Add-PrintWear $g 420 78 622 624 ($seed + 81) 3000 $cover
        $st = Enter-SheetAge $g 404 62 654 656 ($seed + 80) $ear
        # folded in three to go in an envelope once; water at the top corner; a cup; a paper clip
        Add-Crease $g 404 281 1058 281 ($seed + 82) 30 62
        Add-Crease $g 404 499 1058 499 ($seed + 83) 30 62
        Add-TideStain $g 1036 84 104 ($seed + 84) (Get-Color 255 150 116 60) 13 32
        Add-CupRing $g 482 628 42 ($seed + 85) (Get-Color 255 98 60 24) 58
        Add-ClipMark $g 448 62 ($seed + 86)
        Add-Blotch $g 990 640 34 22 (Get-Shade (Get-Color 255 80 76 70) 16)
        Add-Blotch $g 1012 662 22 28 (Get-Shade (Get-Color 255 80 76 70) 14)
        $g.Restore($st)
        Add-DogEar $g 404 62 654 656 $ear $cover
    }
    # dust over the open folder, thickest along the bottom and in the fold
    # Pale dust shows on the board and the spine, grey dust on the paper.
    $dustPale = Get-Color 255 250 246 234
    $dustGrey = Get-Color 255 96 88 74
    Add-Dust $g 2 28 1086 710 ($seed + 91) 5200 $dustPale ($(if ($soviet) { 80 } else { 84 })) $true
    Add-Dust $g 2 28 1086 710 ($seed + 94) 1500 $dustGrey 44 $true
    Add-Dust $g 362 28 36 710 ($seed + 92) 700 $dustPale 80 $true
    Add-Mottle $g 2 660 1086 78 ($seed + 93) 34 18 80 ($(if ($soviet) { 20 } else { 16 })) $dustPale $dustPale
    Add-Mottle $g 362 28 36 710 ($seed + 95) 16 10 40 14 $dustPale $dustPale
    $g.Restore($whole)
    $bb.Dispose(); $bd.Dispose(); $tab.Dispose(); $tab2.Dispose(); $back.Dispose(); $front.Dispose(); $outline.Dispose()
    Save-Png $bmp $g $name
}

function New-Sheet([string]$name, $paper, [int]$seed, [bool]$soviet) {
    $c = New-Canvas 668 672; $bmp = $c[0]; $g = $c[1]
    $ear = if ($Wear -gt 0) { 20 } else { 0 }
    $ground = if ($Wear -gt 0) { $paper } else { $null }
    Add-Sheet $g 2 2 654 656 $paper $seed $ear
    $rule = New-Object System.Drawing.Pen((Get-Color 120 60 50 40), 1)
    $g.DrawLine($rule, 28, 88, 632, 88)
    $g.DrawLine($rule, 28, 91, 632, 91)
    $rule.Dispose()
    if ($soviet) {
        Add-Stamp $g 'СЕКРЕТНО' 540 606 -7 30 (Get-Color 70 92 52 132) ($seed + 3) 'Arial' $ground
    } else {
        Add-Stamp $g 'SECRET' 548 606 -8 34 (Get-Color 62 170 25 25) ($seed + 3) 'Arial Black' $ground
    }
    # kept light where the file is typed: the marks are at the edges and corners
    $st = Enter-SheetAge $g 2 2 654 656 ($seed + 20) $ear
    Add-Crease $g 2 221 656 221 ($seed + 21) 20 46
    Add-Crease $g 2 439 656 439 ($seed + 22) 20 46
    if ($soviet) {
        Add-TideStain $g 18 648 96 ($seed + 23) (Get-Color 255 150 116 60) 11 28
        Add-CupRing $g 596 498 38 ($seed + 24) (Get-Color 255 98 60 24) 34
    } else {
        Add-TideStain $g 664 372 82 ($seed + 23) (Get-Color 255 150 116 60) 11 28
        Add-Blotch $g 60 618 30 20 (Get-Shade (Get-Color 255 80 76 70) 15)
        Add-Blotch $g 84 640 20 26 (Get-Shade (Get-Color 255 80 76 70) 13)
    }
    $g.Restore($st)
    Add-Fastener $g 329 20 ($seed + 25)
    Add-DogEar $g 2 2 654 656 $ear $paper
    Save-Png $bmp $g $name
}

function New-Row([string]$name, $ink) {
    # one line of the register: a ruled line under it and a tick at the margin
    $c = New-Canvas 316 72; $bmp = $c[0]; $g = $c[1]
    $hit = New-Object System.Drawing.SolidBrush((Get-Color 10 120 90 40))
    $g.FillRectangle($hit, 0, 0, 316, 71)
    $pen = New-Object System.Drawing.Pen($ink, 1)
    $pen.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
    $g.DrawLine($pen, 4, 70, 312, 70)
    $pen.Dispose(); $hit.Dispose()
    Save-Png $bmp $g $name
}

function New-WmdTab([string]$name, $board, $boardDark, [string]$text, [string]$face, $ink, [int]$seed, [bool]$soviet) {
    # a folder tab standing out of the right-hand edge of the WMD window
    $c = New-Canvas 46 190; $bmp = $c[0]; $g = $c[1]
    $bd = New-Object System.Drawing.SolidBrush($boardDark)
    $bb = New-Object System.Drawing.SolidBrush($board)
    $outer = Get-RoundRect -10 0 56 190 9
    $g.FillPath($bd, $outer)
    $inner = Get-RoundRect -10 2 54 186 8
    $g.FillPath($bb, $inner)
    Add-Grain $g 0 2 44 186 $seed 700 ($(if ($soviet) { 26 } else { 14 })) $soviet
    $state = $g.Save()
    $g.TranslateTransform(22, 95)
    $g.RotateTransform(90)
    $font = New-Object System.Drawing.Font($face, 17, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
    $br = New-Object System.Drawing.SolidBrush($ink)
    $sz = $g.MeasureString($text, $font)
    $g.DrawString($text, $font, $br, - $sz.Width / 2, - $sz.Height / 2)
    $g.Restore($state)
    # handled more than anything else in the window: rubbed print, pale edges, dirt
    $pale = if ($soviet) { Get-Color 255 216 206 186 } else { Get-Color 255 244 228 186 }
    $dirt = if ($soviet) { Get-Color 255 62 52 36 } else { Get-Color 255 104 72 28 }
    $state = $g.Save()
    $g.SetClip($inner, $Intersect)
    Add-PrintWear $g 8 16 28 158 ($seed + 1) 150 $board
    Add-Mottle $g 0 2 44 186 ($seed + 2) 12 8 30 ($(if ($soviet) { 16 } else { 12 })) $dirt $pale
    Add-EdgeGrime $g -10 2 54 186 8 9 40 $dirt
    Add-Scratches $g 0 2 44 186 ($seed + 3) 5 $pale 46
    Add-EdgeScuffs $g 0 2 44 2 ($seed + 4) $pale 120
    Add-EdgeScuffs $g 44 2 44 188 ($seed + 5) $pale 120
    Add-EdgeScuffs $g 0 188 44 188 ($seed + 6) $pale 120
    Add-CornerWear $g 44 2 ($seed + 7) $pale 110
    Add-CornerWear $g 44 188 ($seed + 8) $pale 110
    Add-Dust $g 0 2 44 186 ($seed + 9) 150 (Get-Color 255 250 246 234) ($(if ($soviet) { 64 } else { 50 })) $true
    $g.Restore($state)
    $font.Dispose(); $br.Dispose(); $bd.Dispose(); $bb.Dispose(); $outer.Dispose(); $inner.Dispose()
    Save-Png $bmp $g $name
}

# ----------------------------------------------------------------------------
# Sheets printed as forms
# ----------------------------------------------------------------------------

# Small print on a form: the captions of boxes and columns.
function Add-FormCaptions($g, [string[]]$words, [int[]]$xs, [int[]]$ys, $color) {
    for ($i = 0; $i -lt $words.Length; $i++) { Add-Text $g $words[$i] $xs[$i] $ys[$i] 9 $color 'Arial' $true $false }
}

# The sheet of a file, printed as a form: boxes for the particulars of the file,
# ruled tables or section rules, a footer, the registry's stamp. The window types
# the values in; only the rules and the captions are printed here, so the
# positions below are the layout's and have to move with the .gui file.
#   ops       Black Operations (CWIC_Espionage_case_files.gui), both papers
#   research  the MKULTRA files (USA_MKUltra_GUI.gui), manila
#   archive   the Directorate's files (WP_Psychotronics_gui.gui), grey
# Captions are in Arial 9 px, which holds at that size in both alphabets.
function New-FormSheet([string]$name, $paper, [int]$seed, [bool]$soviet, [string]$kind) {
    $c = New-Canvas 668 672; $bmp = $c[0]; $g = $c[1]
    $ear = if ($Wear -gt 0) { 20 } else { 0 }
    $ground = if ($Wear -gt 0) { $paper } else { $null }
    Add-Sheet $g 2 2 654 656 $paper $seed $ear
    $printInk = Get-Color 200 52 44 36
    $rule = New-Object System.Drawing.Pen((Get-Color 150 60 50 40), 1)
    $faint = New-Object System.Drawing.Pen((Get-Color 80 60 50 40), 1)
    $dots = New-Object System.Drawing.Pen((Get-Color 150 60 50 40), 1)
    $dots.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dot
    # under the title
    $g.DrawLine($rule, 28, 82, 632, 82)
    $g.DrawLine($rule, 28, 85, 632, 85)
    if ($kind -eq 'ops') {
        # the particulars: two rows of boxes, a caption in the corner of each
        $g.DrawRectangle($rule, 28, 94, 604, 64)
        $g.DrawLine($rule, 28, 126, 632, 126)
        foreach ($bx in @(120, 252, 448)) { $g.DrawLine($rule, $bx, 94, $bx, 126) }
        $g.DrawLine($rule, 328, 126, 328, 158)
        $caps = if ($soviet) {
            @('ДЕЛО №', 'ШИФР', 'ОСНОВАНИЕ', 'РАЙОН', 'ВЕДОМСТВО', 'СОСТОЯНИЕ')
        } else {
            @('FILE NO.', 'CODE NAME', 'AUTHORITY', 'AREA', 'OWNER', 'STATUS')
        }
        Add-FormCaptions $g $caps @(31, 123, 255, 451, 31, 331) @(95, 95, 95, 95, 127, 127) $printInk
        # the record: a heading band, five ruled lines, three columns
        $g.DrawRectangle($rule, 28, 348, 604, 144)
        $g.DrawLine($rule, 28, 362, 632, 362)
        foreach ($ry in @(388, 414, 440, 466)) { $g.DrawLine($dots, 29, $ry, 631, $ry) }
        foreach ($bx in @(96, 432)) { $g.DrawLine($rule, $bx, 348, $bx, 492) }
        $heads = if ($soviet) { @('ШАГИ', 'ЭТАП', 'ОТМЕТКА') } else { @('STEPS', 'PHASE', 'STATE') }
        Add-FormCaptions $g $heads @(31, 99, 435) @(349, 349, 349) $printInk
        $formNo = if ($soviet) { 'ФОРМА 2-Б' } else { 'FORM 2-B' }
    } elseif ($kind -eq 'research') {
        # the particulars: four rows of boxes
        $g.DrawRectangle($rule, 28, 94, 604, 112)
        foreach ($ry in @(122, 150, 178)) { $g.DrawLine($rule, 28, $ry, 632, $ry) }
        foreach ($bx in @(120, 290)) { $g.DrawLine($rule, $bx, 94, $bx, 122) }
        Add-FormCaptions $g @('FILE NO.', 'STATUS', 'STAGE', 'OWNER', 'COMMITMENT', 'RECORDED HARM') @(31, 123, 293, 31, 31, 31) @(95, 95, 95, 123, 151, 179) $printInk
        # the record: a heading band, four numbered lines, three columns
        $g.DrawRectangle($rule, 28, 458, 604, 110)
        $g.DrawLine($rule, 28, 472, 632, 472)
        foreach ($ry in @(496, 520, 544)) { $g.DrawLine($dots, 29, $ry, 631, $ry) }
        foreach ($bx in @(48, 314)) { $g.DrawLine($rule, $bx, 458, $bx, 568) }
        Add-FormCaptions $g @('NO.', 'ITEM', 'FINDING', '1', '2', '3', '4') @(29, 51, 317, 33, 33, 33, 33) @(459, 459, 459, 479, 503, 527, 551) $printInk
        $formNo = 'FORM 7-R'
    } else {
        # the particulars: two rows of boxes
        $g.DrawRectangle($rule, 28, 94, 604, 56)
        $g.DrawLine($rule, 28, 122, 632, 122)
        $g.DrawLine($rule, 120, 94, 120, 122)
        Add-FormCaptions $g @('ДЕЛО №', 'СОСТОЯНИЕ', 'ВЕДОМСТВО') @(31, 123, 31) @(95, 95, 123) $printInk
        # a hairline over each of the four lower sections
        foreach ($ry in @(334, 410, 486, 546)) { $g.DrawLine($faint, 28, $ry, 632, $ry) }
        $formNo = 'ФОРМА 4-А'
    }
    # the footer
    $g.DrawLine($rule, 28, 640, 632, 640)
    if ($soviet) {
        Add-Text $g ($formNo + '    ЭКЗ. ЕДИНСТВЕННЫЙ    ИЗ ПОМЕЩЕНИЯ НЕ ВЫНОСИТЬ') 27 642 9 $printInk 'Arial' $true $false
        Add-Text $g 'ЛИСТ 1' 590 642 9 $printInk 'Arial' $true $false
    } else {
        Add-Text $g ($formNo + '    REGISTRY COPY    NOT TO LEAVE THE READING ROOM') 27 642 9 $printInk 'Arial' $true $false
        Add-Text $g 'SHEET 1 OF 1' 566 642 9 $printInk 'Arial' $true $false
    }
    $rule.Dispose(); $faint.Dispose(); $dots.Dispose()
    if ($ground) { Add-PrintWear $g 28 82 604 570 ($seed + 4) 700 $ground }
    # the registry's stamp by the title, the classification at the foot
    if ($soviet) {
        Add-Stamp $g 'УЧТЕНО' 86 50 -11 15 (Get-Color 66 92 52 132) ($seed + 5) 'Arial' $ground
        Add-Stamp $g 'СЕКРЕТНО' 540 598 -7 30 (Get-Color 70 92 52 132) ($seed + 3) 'Arial' $ground
    } else {
        Add-Stamp $g 'REGISTRY' 88 50 -11 15 (Get-Color 66 34 58 128) ($seed + 5) 'Arial' $ground
        Add-Stamp $g 'SECRET' 548 598 -8 34 (Get-Color 62 170 25 25) ($seed + 3) 'Arial Black' $ground
    }
    $st = Enter-SheetAge $g 2 2 654 656 ($seed + 20) $ear
    Add-Crease $g 2 221 656 221 ($seed + 21) 20 46
    Add-Crease $g 2 439 656 439 ($seed + 22) 20 46
    if ($soviet) {
        Add-TideStain $g 18 648 96 ($seed + 23) (Get-Color 255 150 116 60) 11 28
        if ($kind -eq 'ops') {
            Add-CupRing $g 590 300 36 ($seed + 24) (Get-Color 255 98 60 24) 30
        } else {
            Add-CupRing $g 596 498 38 ($seed + 24) (Get-Color 255 98 60 24) 34
        }
    } else {
        Add-TideStain $g 664 372 82 ($seed + 23) (Get-Color 255 150 116 60) 11 28
        Add-Blotch $g 60 618 30 20 (Get-Shade (Get-Color 255 80 76 70) 15)
        Add-Blotch $g 84 640 20 26 (Get-Shade (Get-Color 255 80 76 70) 13)
    }
    $g.Restore($st)
    Add-Fastener $g 329 20 ($seed + 25)
    Add-DogEar $g 2 2 654 656 $ear $paper
    Save-Png $bmp $g $name
}

# The marks in the STEPS column of a Black Operations record: an empty box for
# each step of a phase, a tick in ink for a step done, a red cross for the one
# that failed.
function New-StepMarks {
    $c = New-Canvas 12 12; $bmp = $c[0]; $g = $c[1]
    $pen = New-Object System.Drawing.Pen((Get-Color 190 52 44 36), 1)
    $g.DrawRectangle($pen, 0, 0, 11, 11)
    $pen.Dispose()
    Save-Png $bmp $g 'ops_step_box.png'

    $c = New-Canvas 18 18; $bmp = $c[0]; $g = $c[1]
    $pen = New-Object System.Drawing.Pen((Get-Color 235 26 38 96), 2.2)
    $pen.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pen.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pen.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
    $g.DrawLines($pen, [System.Drawing.PointF[]]@((Get-Point 2.5 9.5), (Get-Point 7 15), (Get-Point 15.5 2.5)))
    $pen.Dispose()
    Save-Png $bmp $g 'ops_step_tick.png'

    $c = New-Canvas 18 18; $bmp = $c[0]; $g = $c[1]
    $pen = New-Object System.Drawing.Pen((Get-Color 235 168 26 26), 2.2)
    $pen.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pen.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
    $g.DrawLine($pen, [single]3, [single]4.5, [single]15, [single]15.5)
    $g.DrawLine($pen, [single]15.5, [single]3.5, [single]3.5, [single]16)
    $pen.Dispose()
    Save-Png $bmp $g 'ops_step_cross.png'
}

# The white card a print is mounted on, a little askew, with its shadow. Leaves
# the transform on the card (its centre is the origin); the caller restores the
# state this returns.
function Enter-PhotoCard($g) {
    $st = $g.Save()
    $g.TranslateTransform(106, 70)
    $g.RotateTransform(-1.6)
    for ($i = 5; $i -ge 1; $i--) {
        $sb = New-Object System.Drawing.SolidBrush((Get-Color 10 0 0 0))
        $g.FillRectangle($sb, -98 + $i, -57 + $i, 196, 116)
        $sb.Dispose()
    }
    $card = New-Object System.Drawing.SolidBrush((Get-Color 255 247 244 234))
    $g.FillRectangle($card, -98, -58, 196, 116)
    $card.Dispose()
    return $st
}

# The steel paper clip that holds the card to the sheet: two loops of wire over
# the top edge of the card.
function Add-PaperClip($g) {
    $steel = New-Object System.Drawing.Pen((Get-Color 255 118 120 124), 2)
    $shine = New-Object System.Drawing.Pen((Get-Color 150 236 236 232), 1)
    $outer = Get-RoundRect 28 2 13 40 6.5
    $inner = Get-RoundRect 31.5 2 7 30 3.5
    $g.DrawPath($steel, $outer); $g.DrawPath($steel, $inner)
    $g.DrawLine($shine, [single]28.5, [single]10, [single]28.5, [single]34)
    $outer.Dispose(); $inner.Dispose(); $steel.Dispose(); $shine.Dispose()
}

# A photograph clipped to a sheet: a print on white card under a paper clip.
# $source is the photograph as downloaded (photos.tsv names it and its licence);
# the print is the full width of the source and starts at its row $cropTop.
function New-PhotoCard([string]$name, [string]$source, [int]$seed, [int]$cropTop) {
    $shot = [System.Drawing.Image]::FromFile($source)
    $c = New-Canvas 212 132; $bmp = $c[0]; $g = $c[1]
    $st = Enter-PhotoCard $g
    # the print: grey with a warm cast, blacks a little lifted, as an old bromide print
    $cm = New-Object System.Drawing.Imaging.ColorMatrix
    $cm.Matrix00 = 0.284; $cm.Matrix01 = 0.275; $cm.Matrix02 = 0.248
    $cm.Matrix10 = 0.558; $cm.Matrix11 = 0.540; $cm.Matrix12 = 0.487
    $cm.Matrix20 = 0.108; $cm.Matrix21 = 0.105; $cm.Matrix22 = 0.095
    $cm.Matrix33 = 1; $cm.Matrix44 = 1
    $cm.Matrix40 = 0.07; $cm.Matrix41 = 0.065; $cm.Matrix42 = 0.055
    $ia = New-Object System.Drawing.Imaging.ImageAttributes
    $ia.SetColorMatrix($cm)
    $cropH = [int][Math]::Round($shot.Width * 106 / 186)
    if ($cropH -gt $shot.Height) { $cropH = $shot.Height }
    if ($cropTop + $cropH -gt $shot.Height) { $cropTop = $shot.Height - $cropH }
    $dest = New-Object System.Drawing.Rectangle(-93, -53, 186, 106)
    $g.DrawImage($shot, $dest, 0, $cropTop, $shot.Width, $cropH, [System.Drawing.GraphicsUnit]::Pixel, $ia)
    $ia.Dispose(); $shot.Dispose()
    $edge = New-Object System.Drawing.Pen((Get-Color 90 60 50 40), 1)
    $g.DrawRectangle($edge, -93, -53, 185, 105)
    $g.DrawRectangle($edge, -98, -58, 195, 115)
    $edge.Dispose()
    if ($Wear -gt 0) {
        Add-Scratches $g -93 -53 186 106 ($seed + 1) 4 (Get-Color 255 244 240 228) 70
        Add-Dust $g -98 -58 196 116 ($seed + 2) 60 (Get-Color 255 70 62 50) 40 $false
        Add-Yellowing $g -98 -58 196 116 14 20 (Get-Color 255 170 130 60)
    }
    $g.Restore($st)
    Add-PaperClip $g
    Save-Png $bmp $g $name
}

# The same card with no print on it: the corner mounts are left, the place of
# the print is paler than the card round it, and a typed slip says it was
# withdrawn. Shown on the sheet of a file that has no photograph.
function New-PhotoMount([string]$name, [int]$seed, [bool]$soviet) {
    $c = New-Canvas 212 132; $bmp = $c[0]; $g = $c[1]
    $st = Enter-PhotoCard $g
    $pale = New-Object System.Drawing.SolidBrush((Get-Color 255 252 250 243))
    $g.FillRectangle($pale, -93, -53, 186, 106)
    $pale.Dispose()
    $edge = New-Object System.Drawing.Pen((Get-Color 90 60 50 40), 1)
    $g.DrawRectangle($edge, -98, -58, 195, 115)
    $edge.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
    $g.DrawRectangle($edge, -93, -53, 185, 105)
    $edge.Dispose()
    # four black paper corners
    $corner = New-Object System.Drawing.SolidBrush((Get-Color 235 44 40 36))
    foreach ($sx in @(-1, 1)) {
        foreach ($sy in @(-1, 1)) {
            $px = 93 * $sx; $py = 53 * $sy
            $g.FillPolygon($corner, [System.Drawing.PointF[]]@((Get-Point $px $py), (Get-Point ($px - 15 * $sx) $py), (Get-Point $px ($py - 15 * $sy))))
        }
    }
    $corner.Dispose()
    $slipInk = Get-Color 215 60 52 44
    if ($soviet) {
        Add-Text $g 'ФОТОГРАФИЯ' 0 -19 14 $slipInk 'Courier New' $true $true
        Add-Text $g 'ИЗЪЯТА' 0 -1 14 $slipInk 'Courier New' $true $true
    } else {
        Add-Text $g 'PHOTOGRAPH' 0 -19 14 $slipInk 'Courier New' $true $true
        Add-Text $g 'WITHDRAWN' 0 -1 14 $slipInk 'Courier New' $true $true
    }
    if ($Wear -gt 0) {
        Add-Dust $g -98 -58 196 116 ($seed + 2) 60 (Get-Color 255 70 62 50) 40 $false
        Add-Yellowing $g -98 -58 196 116 14 20 (Get-Color 255 170 130 60)
    }
    $g.Restore($st)
    Add-PaperClip $g
    Save-Png $bmp $g $name
}

$manila = Get-Color 255 214 181 118
$manilaDark = Get-Color 255 170 136 80
$usPaper = Get-Color 255 241 235 216
$board = Get-Color 255 176 162 138
$boardDark = Get-Color 255 122 110 90
$sovPaper = Get-Color 255 232 228 212
$usInk = Get-Color 120 60 50 40

New-Folder 'usa_case_folder.png' $manila $manilaDark $usPaper 1953 $false
New-Sheet 'usa_case_sheet.png' $usPaper 1954 $false
New-Row 'usa_case_row.png' $usInk
New-WmdTab 'usa_wmd_tab.png' $manila $manilaDark 'CASE FILES' 'Courier New' (Get-Color 235 60 40 20) 1955 $false
New-WmdTab 'usa_blackops_tab.png' $manila $manilaDark 'BLACK OPS' 'Courier New' (Get-Color 235 60 40 20) 1956 $false

New-Folder 'sov_case_folder.png' $board $boardDark $sovPaper 1965 $true
New-Sheet 'sov_case_sheet.png' $sovPaper 1966 $true
New-Row 'sov_case_row.png' $usInk
New-WmdTab 'sov_wmd_tab.png' $board $boardDark 'ДЕЛО' 'Times New Roman' (Get-Color 235 34 30 28) 1967 $true
New-WmdTab 'sov_blackops_tab.png' $board $boardDark 'ОПЕРАЦИИ' 'Times New Roman' (Get-Color 235 34 30 28) 1968 $true

# The sheets printed as forms, the marks of the Black Operations STEPS column,
# the empty photograph mounts, and the photographs clipped to the sheets.
New-FormSheet 'usa_ops_sheet.png' $usPaper 1957 $false 'ops'
New-FormSheet 'sov_ops_sheet.png' $sovPaper 1969 $true 'ops'
New-FormSheet 'usa_research_sheet.png' $usPaper 1958 $false 'research'
New-FormSheet 'sov_archive_sheet.png' $sovPaper 1970 $true 'archive'
New-StepMarks
New-PhotoMount 'usa_photo_none.png' 1959 $false
New-PhotoMount 'sov_photo_none.png' 1971 $true
if ($Photos) {
    foreach ($row in (Import-Csv -Delimiter "`t" -Path (Join-Path $PSScriptRoot 'photos.tsv'))) {
        $shotPath = Join-Path $Photos $row.source_file
        if (Test-Path $shotPath) {
            New-PhotoCard $row.card $shotPath ([int]$row.seed) ([int]$row.crop_top)
        } else {
            Write-Output ("skipped {0}: {1} is not in {2}" -f $row.card, $row.source_file, $Photos)
        }
    }
}

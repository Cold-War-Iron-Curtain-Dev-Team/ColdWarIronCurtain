# Draws the textures of the MKUltra and Warsaw Pact case-file windows: the open
# folder, the paper sheet a file is typed on, the register row, and the folder tab
# that hangs off the WMD window. Everything is drawn here from shapes and system
# fonts, so there is no source artwork to keep.
#
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File make_case_file_art.ps1 -Out <folder>
#
# Windows PowerShell 5.1 (System.Drawing). Output is PNG, straight alpha.
param([Parameter(Mandatory = $true)][string]$Out)

Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Out | Out-Null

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
    $g.SetClip((New-Object System.Drawing.Rectangle($x, $y, $w, $h)), [System.Drawing.Drawing2D.CombineMode]::Intersect)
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

function Add-Sheet($g, [int]$x, [int]$y, [int]$w, [int]$h, $paper, [int]$seed) {
    # soft shadow, then the sheet
    for ($i = 6; $i -ge 1; $i--) {
        $sb = New-Object System.Drawing.SolidBrush((Get-Color 9 0 0 0))
        $g.FillRectangle($sb, $x + $i, $y + $i + 1, $w, $h)
        $sb.Dispose()
    }
    $pb = New-Object System.Drawing.SolidBrush($paper)
    $g.FillRectangle($pb, $x, $y, $w, $h)
    $pb.Dispose()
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
}

# A rubber stamp: framed text, turned, with ink that did not take everywhere.
function Add-Stamp($g, [string]$text, [single]$cx, [single]$cy, [single]$angle, [single]$size, $ink, [int]$seed, [string]$face) {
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
    # ink that did not take: speckle with source-copy transparency
    $rnd = New-Object System.Random($seed)
    $old = $g.CompositingMode
    $g.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceOver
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

function Add-Fastener($g, [single]$cx, [single]$y) {
    # two-prong file fastener holding the sheets at the top
    $metal = New-Object System.Drawing.SolidBrush((Get-Color 255 150 150 146))
    $dark = New-Object System.Drawing.Pen((Get-Color 200 70 70 68), 1)
    foreach ($dx in @(-58, 58)) {
        $hole = New-Object System.Drawing.SolidBrush((Get-Color 255 60 50 36))
        $g.FillEllipse($hole, $cx + $dx - 5, $y - 5, 10, 10)
        $hole.Dispose()
    }
    $path = Get-RoundRect ($cx - 70) ($y - 4) 140 8 4
    $g.FillPath($metal, $path); $g.DrawPath($dark, $path)
    $path.Dispose(); $metal.Dispose(); $dark.Dispose()
}

function Save-Png($bmp, $g, [string]$name) {
    $g.Dispose()
    $path = Join-Path $Out $name
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Output ("wrote {0}" -f $name)
}

function New-Folder([string]$name, $board, $boardDark, $paper, [int]$seed, [bool]$soviet) {
    $c = New-Canvas 1090 740; $bmp = $c[0]; $g = $c[1]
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
    # grain on the board and on the tab only, never on the clear area beside the tab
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
    if ($soviet) {
        # cloth spine of a Soviet board folder
        $cloth = New-Object System.Drawing.SolidBrush((Get-Color 255 58 54 50))
        $g.FillRectangle($cloth, 366, 28, 26, 710)
        $cloth.Dispose()
        Add-Grain $g 366 28 26 710 ($seed + 5) 950 30 $true
    }
    # left: the register sheet
    Add-Sheet $g 28 62 332 656 $paper ($seed + 1)
    Add-Fastener $g 194 80
    # right: what the folder shows before a file is taken out
    if ($soviet) {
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
        Add-Stamp $g 'СОВЕРШЕННО СЕКРЕТНО' 737 92 -3 26 (Get-Color 205 92 52 132) ($seed + 9) 'Arial'
    } else {
        # a plain cover sheet with a red border
        Add-Sheet $g 404 62 654 656 (Get-Color 255 244 240 226) ($seed + 2)
        $red = Get-Color 225 168 28 28
        $hatch = New-Object System.Drawing.Drawing2D.HatchBrush([System.Drawing.Drawing2D.HatchStyle]::WideUpwardDiagonal, $red, (Get-Color 255 244 240 226))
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
    }
    $bb.Dispose(); $bd.Dispose(); $tab.Dispose(); $tab2.Dispose(); $back.Dispose(); $front.Dispose()
    Save-Png $bmp $g $name
}

function New-Sheet([string]$name, $paper, [int]$seed, [bool]$soviet) {
    $c = New-Canvas 668 672; $bmp = $c[0]; $g = $c[1]
    Add-Sheet $g 2 2 654 656 $paper $seed
    Add-Fastener $g 329 20
    $rule = New-Object System.Drawing.Pen((Get-Color 120 60 50 40), 1)
    $g.DrawLine($rule, 28, 88, 632, 88)
    $g.DrawLine($rule, 28, 91, 632, 91)
    $rule.Dispose()
    if ($soviet) {
        Add-Stamp $g 'СЕКРЕТНО' 540 606 -7 30 (Get-Color 70 92 52 132) ($seed + 3) 'Arial'
    } else {
        Add-Stamp $g 'SECRET' 548 606 -8 34 (Get-Color 62 170 25 25) ($seed + 3) 'Arial Black'
    }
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
    $font.Dispose(); $br.Dispose(); $bd.Dispose(); $bb.Dispose(); $outer.Dispose(); $inner.Dispose()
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

New-Folder 'sov_case_folder.png' $board $boardDark $sovPaper 1965 $true
New-Sheet 'sov_case_sheet.png' $sovPaper 1966 $true
New-Row 'sov_case_row.png' $usInk
New-WmdTab 'sov_wmd_tab.png' $board $boardDark 'ДЕЛО' 'Times New Roman' (Get-Color 235 34 30 28) 1967 $true

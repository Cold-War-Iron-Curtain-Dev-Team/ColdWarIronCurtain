# Makes the tall pictures of the newspaper events (185 x 460, the slot of this mod's news
# window) from photographs: the picture across the top, its caption and credit under it,
# and a column of type too small to read below, as in a newspaper.
#
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File make_photo_cards.ps1 -Table <tsv> -Out <folder> [-Prefix cwic_news_] [-Only slug,slug]
#
# The table is tab-separated, one picture a line:
#   slug, source file, width, height, focus box x,y,w,h, licence, caption, author, source page[, crop x,y,w,h]
# The source photographs are not kept in the repository; pictures.tsv beside this script
# says where each came from, and Museum_Picture_Credits.md is made from it.
# A fixed crop in the last column replaces the crop worked out from the focus box.
# Windows PowerShell 5.1.
param([Parameter(Mandatory = $true)][string]$Table, [Parameter(Mandatory = $true)][string]$Out, [string]$Prefix = 'cwic_news_', [string]$Only = '')

Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Out | Out-Null
$CardW = 185; $CardH = 460      # not $W and $H: names are case-insensitive and Get-Crop has $w and $h
$MaxPhoto = 330; $MinPhoto = 132

function Get-Color([int]$a, [int]$r, [int]$gr, [int]$b) { return [System.Drawing.Color]::FromArgb($a, $r, $gr, $b) }
$Ink = Get-Color 255 30 28 26
$Paper = Get-Color 255 234 230 219

# The part of the photograph to show: the focus box with a margin, made no taller than the
# picture area allows and no wider than leaves a strip.
function Get-Crop([int]$iw, [int]$ih, [double[]]$f, [bool]$whole) {
    if ($whole -or $f.Count -ne 4) { $x = 0.0; $y = 0.0; $w = [double]$iw; $h = [double]$ih }
    else {
        $mx = $f[2] * 0.10; $my = $f[3] * 0.10
        $x = [Math]::Max(0, $f[0] - $mx); $y = [Math]::Max(0, $f[1] - $my)
        $w = [Math]::Min($iw - $x, $f[2] + 2 * $mx); $h = [Math]::Min($ih - $y, $f[3] + 2 * $my)
    }
    $cx = if ($f.Count -eq 4) { $f[0] + $f[2] / 2 } else { $iw / 2 }
    $cy = if ($f.Count -eq 4) { $f[1] + $f[3] / 2 } else { $ih / 2 }
    $maxAspect = $CardW / $MinPhoto; $minAspect = $CardW / $MaxPhoto
    if (($w / $h) -gt $maxAspect) {
        # too wide: take in more of the photograph above and below first, then trim the sides
        $want = [Math]::Min($ih, $w / $maxAspect)
        $y = [Math]::Max(0, [Math]::Min($ih - $want, $cy - $want / 2)); $h = $want
        if (($w / $h) -gt $maxAspect) { $nw = $h * $maxAspect; $x = [Math]::Max(0, [Math]::Min($iw - $nw, $cx - $nw / 2)); $w = $nw }
    }
    if (($w / $h) -lt $minAspect) {
        # too tall: widen first, then trim top and bottom about the subject
        $want = [Math]::Min($iw, $h * $minAspect)
        $x = [Math]::Max(0, [Math]::Min($iw - $want, $cx - $want / 2)); $w = $want
        if (($w / $h) -lt $minAspect) { $nh = $w / $minAspect; $y = [Math]::Max(0, [Math]::Min($ih - $nh, $cy - $nh / 2)); $h = $nh }
    }
    return @($x, $y, $w, $h)
}

function Get-Lines($g, [string]$text, $font, [single]$width) {
    $lines = @(); $cur = ''
    foreach ($word in ($text -split ' ')) {
        $trial = if ($cur) { "$cur $word" } else { $word }
        if ($g.MeasureString($trial, $font).Width -le $width -or -not $cur) { $cur = $trial } else { $lines += $cur; $cur = $word }
    }
    if ($cur) { $lines += $cur }
    return , $lines
}

function Get-Credit([string]$author, [string]$licence) {
    if ($licence -eq 'CWIC illustration') { return "Illustration: $author" }
    if ($licence -eq 'CWIC portrait') { return "Portrait: $author" }
    $a = ($author -replace '\s*\(.*$', '' -replace '\s+from\s+.*$', '' -replace ';.*$', '').Trim()
    if ($a.Length -gt 40) { $a = $a.Substring(0, 40).TrimEnd() }
    if ($licence -match 'NONFREE') { if ($a) { return "(c) $a" } else { return '(c) the publisher' } }
    if (-not $a -or $a -match '^Unknown') { return $licence }
    return "Photo: $a, $licence"
}

$wanted = @(); if ($Only) { $wanted = $Only -split ',' }
$made = 0
foreach ($line in (Get-Content -LiteralPath $Table -Encoding UTF8)) {
    if (-not $line.Trim()) { continue }
    $c = $line -split "`t"
    $slug = $c[0]
    if ($wanted.Count -and ($wanted -notcontains $slug)) { continue }
    $src = [System.Drawing.Image]::FromFile($c[1])
    $focus = @(); if ($c[4]) { $focus = [double[]]($c[4] -split ',') }
    $whole = ($c[5] -match 'NONFREE') -and ($src.Width -le 420)
    if ($c.Count -gt 9 -and $c[9]) { $crop = [double[]]($c[9] -split ',') } else { $crop = Get-Crop $src.Width $src.Height $focus $whole }
    $ph = [int][Math]::Round($CardW * $crop[3] / $crop[2])
    if ($ph -gt $MaxPhoto) { $ph = $MaxPhoto }

    $bmp = New-Object System.Drawing.Bitmap($CardW, $CardH, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = 'AntiAlias'; $g.InterpolationMode = 'HighQualityBicubic'; $g.PixelOffsetMode = 'HighQuality'
    $g.TextRenderingHint = 'AntiAlias'
    $g.Clear($Paper)
    $attr = New-Object System.Drawing.Imaging.ImageAttributes
    $attr.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $g.DrawImage($src, (New-Object System.Drawing.Rectangle 0, 0, $CardW, $ph), [single]$crop[0], [single]$crop[1], [single]$crop[2], [single]$crop[3], [System.Drawing.GraphicsUnit]::Pixel, $attr)
    $attr.Dispose(); $src.Dispose()
    $pen = New-Object System.Drawing.Pen($Ink, 1.5); $g.DrawLine($pen, 0, $ph, $CardW, $ph); $pen.Dispose()

    # caption, then the credit in small italics
    $y = $ph + 7
    $capFont = New-Object System.Drawing.Font('Georgia', 12, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
    $inkBrush = New-Object System.Drawing.SolidBrush($Ink)
    foreach ($ln in (Get-Lines $g $c[6] $capFont 171)) { $g.DrawString($ln, $capFont, $inkBrush, 6, $y); $y += 14 }
    $capFont.Dispose()
    $y += 3
    $credFont = New-Object System.Drawing.Font('Georgia', 9.5, [System.Drawing.FontStyle]::Italic, [System.Drawing.GraphicsUnit]::Pixel)
    $grey = New-Object System.Drawing.SolidBrush((Get-Color 255 104 99 90))
    foreach ($ln in (Get-Lines $g (Get-Credit $c[7] $c[5]) $credFont 171)) { $g.DrawString($ln, $credFont, $grey, 6, $y); $y += 11 }
    $credFont.Dispose(); $inkBrush.Dispose(); $grey.Dispose()

    # the rest of the column: a rule and type too small to read
    $rnd = New-Object System.Random(([Math]::Abs($slug.GetHashCode()) % 100000))
    $y += 8
    if ($y -lt ($CardH - 26)) {
        $pen = New-Object System.Drawing.Pen($Ink, 1); $g.DrawLine($pen, 8, $y, $CardW - 8, $y); $pen.Dispose()
        $y += 11
        $bar = New-Object System.Drawing.Pen((Get-Color 150 96 92 84), 2.2)
        $inPara = 0; $paraLen = 3 + $rnd.Next(4)
        while ($y -lt ($CardH - 10)) {
            $x1 = if ($inPara -eq 0) { 18 } else { 8 }
            $x2 = if ($inPara -eq ($paraLen - 1)) { 60 + $rnd.Next(80) } else { $CardW - 8 - $rnd.Next(6) }
            $g.DrawLine($bar, $x1, $y, $x2, $y)
            $y += 9; $inPara++
            if ($inPara -ge $paraLen) { $inPara = 0; $paraLen = 3 + $rnd.Next(4); $y += 5 }
        }
        $bar.Dispose()
    }
    # paper grain over the lower part only, so the photograph stays clean
    for ($i = 0; $i -lt 1500; $i++) {
        $col = if ($rnd.Next(2) -eq 0) { Get-Color (6 + $rnd.Next(18)) 60 50 30 } else { Get-Color (6 + $rnd.Next(22)) 255 252 240 }
        $b = New-Object System.Drawing.SolidBrush($col)
        $g.FillRectangle($b, $rnd.Next($CardW), $ph + 2 + $rnd.Next([Math]::Max(1, $CardH - $ph - 2)), 1 + $rnd.Next(2), 1)
        $b.Dispose()
    }
    $g.Dispose()
    $bmp.Save((Join-Path $Out ($Prefix + $slug + '.png')), [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    $made++
}
Write-Output ("made {0} pictures in {1}" -f $made, $Out)

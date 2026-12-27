# text.ps1 OUT : the two banner texts as 256x85 8-bit coverage (Link 2 Players, Local), in the shape of the game's own
param([string]$Out)
Add-Type -AssemblyName System.Drawing
$all = New-Object System.Collections.Generic.List[byte]
foreach ($t in 'Link 2 Players', 'Local') {
    $b = New-Object System.Drawing.Bitmap 256, 85; $g = [System.Drawing.Graphics]::FromImage($b)
    $g.SmoothingMode = 'AntiAlias'; $g.Clear([System.Drawing.Color]::Black)
    $p = New-Object System.Drawing.Drawing2D.GraphicsPath
    $f = New-Object System.Drawing.FontFamily 'Arial Narrow'
    $p.AddString($t, $f, 1, 40, (New-Object System.Drawing.PointF 0, 0), [System.Drawing.StringFormat]::GenericTypographic)
    $r = $p.GetBounds(); $m = New-Object System.Drawing.Drawing2D.Matrix
    $m.Translate(8, 9); $m.Scale(0.80, 1.12); $m.Translate(-$r.X, -$r.Y); $p.Transform($m)
    $g.FillPath([System.Drawing.Brushes]::White, $p)
    for ($y = 0; $y -lt 85; $y++) { for ($x = 0; $x -lt 256; $x++) { $all.Add($b.GetPixel($x, $y).R) } }
}
[IO.File]::WriteAllBytes($Out, $all.ToArray())

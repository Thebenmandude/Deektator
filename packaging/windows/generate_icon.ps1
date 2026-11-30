# Generate the multi-size Windows icon used by the window and release executable.
Add-Type -AssemblyName System.Drawing

$destination = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\deektator\assets\deektator.ico'))
[System.IO.Directory]::CreateDirectory([System.IO.Path]::GetDirectoryName($destination)) | Out-Null

$canvas = [System.Drawing.Bitmap]::new(256, 256, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$graphics = [System.Drawing.Graphics]::FromImage($canvas)
$graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$graphics.Clear([System.Drawing.Color]::Transparent)
$purple = [System.Drawing.SolidBrush]::new([System.Drawing.ColorTranslator]::FromHtml('#30205F'))
$white = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::White)
$mint = [System.Drawing.SolidBrush]::new([System.Drawing.ColorTranslator]::FromHtml('#73E1C3'))
$stand = [System.Drawing.Pen]::new([System.Drawing.Color]::White, 17)
$stand.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
$stand.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
$path = [System.Drawing.Drawing2D.GraphicsPath]::new()
$path.AddArc(12, 12, 72, 72, 180, 90)
$path.AddArc(172, 12, 72, 72, 270, 90)
$path.AddArc(172, 172, 72, 72, 0, 90)
$path.AddArc(12, 172, 72, 72, 90, 90)
$path.CloseFigure()
$graphics.FillPath($purple, $path)
$graphics.FillEllipse($white, 99, 49, 58, 103)
$graphics.DrawArc($stand, 76, 89, 104, 101, 0, 180)
$graphics.DrawLine($stand, 128, 190, 128, 210)
$graphics.DrawLine($stand, 96, 211, 160, 211)
$graphics.FillEllipse($mint, 174, 45, 25, 25)

$sizes = @(16, 24, 32, 48, 64, 128, 256)
$images = foreach ($size in $sizes) {
    $bitmap = [System.Drawing.Bitmap]::new($size, $size, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $scaled = [System.Drawing.Graphics]::FromImage($bitmap)
    $scaled.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $scaled.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $scaled.DrawImage($canvas, 0, 0, $size, $size)
    $stream = [System.IO.MemoryStream]::new()
    $bitmap.Save($stream, [System.Drawing.Imaging.ImageFormat]::Png)
    $scaled.Dispose()
    $bitmap.Dispose()
    ,$stream.ToArray()
    $stream.Dispose()
}

$stream = [System.IO.File]::Create($destination)
$writer = [System.IO.BinaryWriter]::new($stream)
$writer.Write([uint16]0)
$writer.Write([uint16]1)
$writer.Write([uint16]$sizes.Count)
$offset = 6 + 16 * $sizes.Count
for ($i = 0; $i -lt $sizes.Count; $i++) {
    $writer.Write([byte]($sizes[$i] % 256))
    $writer.Write([byte]($sizes[$i] % 256))
    $writer.Write([byte]0)
    $writer.Write([byte]0)
    $writer.Write([uint16]1)
    $writer.Write([uint16]32)
    $writer.Write([uint32]$images[$i].Length)
    $writer.Write([uint32]$offset)
    $offset += $images[$i].Length
}
foreach ($image in $images) { $writer.Write([byte[]]$image) }
$writer.Dispose()

$stand.Dispose()
$mint.Dispose()
$white.Dispose()
$purple.Dispose()
$path.Dispose()
$graphics.Dispose()
$canvas.Dispose()
Write-Output $destination

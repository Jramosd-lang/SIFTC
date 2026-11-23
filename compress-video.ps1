# =============================================================================
# compress-video.ps1
# Comprime videos exportados desde Clipchamp usando FFmpeg + H.264/H.265
# =============================================================================
# USO:
#   .\compress-video.ps1 -Input "C:\ruta\video.mp4"
#   .\compress-video.ps1 -Input "C:\ruta\video.mp4" -Quality alta
#   .\compress-video.ps1 -Input "C:\ruta\video.mp4" -Codec h265 -Quality baja
#   .\compress-video.ps1 -Input "C:\ruta\video.mp4" -OutputDir "C:\ruta\salida"
# =============================================================================

param(
    [Parameter(Mandatory=$true)]
    [string]$Input,

    [ValidateSet("muy_alta", "alta", "media", "baja", "muy_baja")]
    [string]$Quality = "alta",

    [ValidateSet("h264", "h265")]
    [string]$Codec = "h264",

    [string]$OutputDir = ""
)

# --- Validar que el archivo exista ---
if (-not (Test-Path $Input)) {
    Write-Host "ERROR: No se encontro el archivo: $Input" -ForegroundColor Red
    exit 1
}

# --- Mapear calidad a CRF (menor = mejor calidad, mayor peso) ---
# H.264: rango util 18-28 | H.265: rango util 20-30
$crfMap = @{
    h264 = @{ muy_alta = 18; alta = 22; media = 26; baja = 30; muy_baja = 35 }
    h265 = @{ muy_alta = 20; alta = 24; media = 28; baja = 32; muy_baja = 38 }
}
$crf = $crfMap[$Codec][$Quality]

# --- Elegir encoder ---
$encoder = if ($Codec -eq "h265") { "libx265" } else { "libx264" }

# --- Construir ruta de salida ---
$inputFile   = Get-Item $Input
$baseName    = $inputFile.BaseName
$outputName  = "${baseName}_compressed_${Quality}.mp4"
$outputPath  = if ($OutputDir -ne "") {
    Join-Path $OutputDir $outputName
} else {
    Join-Path $inputFile.DirectoryName $outputName
}

# --- Mostrar info antes de empezar ---
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  COMPRESOR DE VIDEO (FFmpeg)"        -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Entrada  : $Input"
Write-Host "  Salida   : $outputPath"
Write-Host "  Codec    : $Codec  |  CRF: $crf  |  Calidad: $Quality"
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# --- Tamaño original ---
$originalSize = [math]::Round($inputFile.Length / 1MB, 2)
Write-Host "Tamano original: $originalSize MB" -ForegroundColor Yellow

# --- Ejecutar FFmpeg ---
$ffmpegArgs = @(
    "-i", $Input,
    "-c:v", $encoder,
    "-crf", $crf,
    "-preset", "slow",          # slow = mejor compresion sin perder calidad
    "-c:a", "aac",
    "-b:a", "128k",             # audio 128kbps es suficiente para la mayoria
    "-movflags", "+faststart",  # optimiza para streaming/web
    "-y",                       # sobreescribir si ya existe
    $outputPath
)

Write-Host "Comprimiendo... (esto puede tardar segun la duracion del video)" -ForegroundColor Cyan
$startTime = Get-Date
ffmpeg @ffmpegArgs 2>&1 | ForEach-Object {
    if ($_ -match "time=") { Write-Host "`r$_" -NoNewline }
}
$elapsed = [math]::Round(((Get-Date) - $startTime).TotalSeconds, 1)

# --- Resultado ---
Write-Host ""
if (Test-Path $outputPath) {
    $newSize = [math]::Round((Get-Item $outputPath).Length / 1MB, 2)
    $savings = [math]::Round((1 - $newSize / $originalSize) * 100, 1)
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Green
    Write-Host "  COMPLETADO en ${elapsed}s"          -ForegroundColor Green
    Write-Host "  Original  : $originalSize MB"       -ForegroundColor Green
    Write-Host "  Comprimido: $newSize MB"             -ForegroundColor Green
    Write-Host "  Ahorro    : $savings%"               -ForegroundColor Green
    Write-Host "  Guardado en: $outputPath"            -ForegroundColor Green
    Write-Host "=====================================" -ForegroundColor Green
} else {
    Write-Host "ERROR: FFmpeg no genero el archivo de salida." -ForegroundColor Red
    exit 1
}

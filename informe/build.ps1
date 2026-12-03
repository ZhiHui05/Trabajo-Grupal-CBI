# Compila la memoria LaTeX con XeLaTeX.
# Uso (desde cualquier carpeta):  .\informe\build.ps1
# Entrada:  informe/latex/main.tex
# Salida:   informe/build/Memoria_Grupo_CBI.pdf
#
# Requiere XeLaTeX (TinyTeX o TeX Live). Si no está en el PATH, se busca en la
# instalación por defecto de TinyTeX en Windows.

$ErrorActionPreference = 'Stop'

$informe = $PSScriptRoot
$latex   = Join-Path $informe 'latex'
$out     = Join-Path $informe 'build'
$main    = Join-Path $latex 'main.tex'

if (-not (Test-Path $main)) {
    throw "No se encuentra la fuente LaTeX: $main"
}
New-Item -ItemType Directory -Force $out | Out-Null

# --- Localizar el motor -----------------------------------------------------
$engine = Get-Command xelatex -ErrorAction SilentlyContinue
if (-not $engine) {
    $candidato = Join-Path $env:APPDATA 'TinyTeX\bin\windows\xelatex.exe'
    if (Test-Path $candidato) {
        $engine = Get-Item $candidato
    }
}
if (-not $engine) {
    throw @'
No se encuentra xelatex. Instala TinyTeX o TeX Live y asegúrate de que
xelatex está en el PATH. En Windows:
  https://yihui.org/tinytex/
  C:\Users\<usuario>\AppData\Roaming\TinyTeX\bin\windows
'@
}

$xelatex = if ($engine.Source) { $engine.Source } else { $engine.FullName }

# --- Compilar ---------------------------------------------------------------
# Se ejecutan al menos dos pasadas para resolver el índice y las referencias;
# una tercera solo si el log pide volver a compilar.
Push-Location $latex
try {
    $passes = 0
    for ($pass = 1; $pass -le 3; $pass++) {
        Write-Host "XeLaTeX, pasada $pass..."
        & $xelatex -interaction=nonstopmode -halt-on-error `
            -output-directory $out main.tex | Out-Null
        $passes = $pass
        if ($LASTEXITCODE -ne 0) {
            break
        }
        if ($pass -ge 2) {
            $log = Join-Path $out 'main.log'
            $pideRepetir = (Test-Path $log) -and
                (Select-String -Path $log -Pattern 'Rerun to get|Label\(s\) may have changed' -Quiet)
            if (-not $pideRepetir) { break }
        }
    }
} finally {
    Pop-Location
}

if ($LASTEXITCODE -ne 0) {
    $log = Join-Path $out 'main.log'
    if (Test-Path $log) {
        Write-Host "--- Últimas líneas de main.log ---" -ForegroundColor Yellow
        Get-Content $log -Tail 40
    }
    throw "XeLaTeX terminó con código $LASTEXITCODE. Revisa informe/build/main.log."
}

$pdf = Join-Path $out 'main.pdf'
if (-not (Test-Path $pdf)) {
    throw "XeLaTeX no generó el PDF esperado: $pdf"
}

$destino = Join-Path $out 'Memoria_Grupo_CBI.pdf'
Copy-Item $pdf $destino -Force
Remove-Item $pdf -Force

Write-Host "Memoria generada: $destino ($passes pasadas)"

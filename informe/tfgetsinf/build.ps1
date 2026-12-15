# Compila la memoria con la plantilla oficial tfgetsinf (ETSINF, UPV).
# Uso:  .\informe\tfgetsinf\build.ps1
# Entrada:  informe/tfgetsinf/memoria.tex
# Salida:   informe/build/Memoria_Grupo_CBI_tfgetsinf.pdf

$ErrorActionPreference = 'Stop'

$src = $PSScriptRoot
$informe = Split-Path $src -Parent
$out = Join-Path $informe 'build\tfgetsinf'
New-Item -ItemType Directory -Force $out | Out-Null

$engine = Get-Command pdflatex -ErrorAction SilentlyContinue
if (-not $engine) {
    $candidato = Join-Path $env:APPDATA 'TinyTeX\bin\windows\pdflatex.exe'
    if (Test-Path $candidato) {
        $engine = Get-Item $candidato
    }
}
if (-not $engine) {
    throw 'No se encuentra pdflatex. Instala TinyTeX o TeX Live y reabre la terminal.'
}
$pdflatex = if ($engine.Source) { $engine.Source } else { $engine.FullName }

Push-Location $src
try {
    for ($pass = 1; $pass -le 3; $pass++) {
        Write-Host "pdfLaTeX, pasada $pass..."
        & $pdflatex -interaction=nonstopmode -halt-on-error `
            -output-directory $out memoria.tex | Out-Null
        if ($LASTEXITCODE -ne 0) {
            $log = Join-Path $out 'memoria.log'
            if (Test-Path $log) {
                Write-Host '--- Últimas líneas de memoria.log ---' -ForegroundColor Yellow
                Get-Content $log -Tail 40
            }
            throw "pdfLaTeX terminó con código $LASTEXITCODE."
        }
    }
} finally {
    Pop-Location
}

$pdf = Join-Path $out 'memoria.pdf'
if (-not (Test-Path $pdf)) {
    throw "pdfLaTeX no generó el PDF esperado: $pdf"
}

$destino = Join-Path $informe 'build\Memoria_Grupo_CBI_tfgetsinf.pdf'
Copy-Item $pdf $destino -Force
Write-Host "Memoria TFG generada: $destino (3 pasadas)"

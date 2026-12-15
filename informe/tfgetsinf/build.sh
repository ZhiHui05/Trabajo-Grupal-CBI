#!/bin/sh
# Compila la memoria con la plantilla oficial tfgetsinf (ETSINF, UPV).
# Uso:  sh informe/tfgetsinf/build.sh

set -eu

SRC="$(cd "$(dirname "$0")" && pwd)"
INFORME="$(dirname "$SRC")"
OUT="$INFORME/build/tfgetsinf"
MAIN="$SRC/memoria.tex"
DEST="$INFORME/build/Memoria_Grupo_CBI_tfgetsinf.pdf"

[ -f "$MAIN" ] || { echo "No se encuentra $MAIN" >&2; exit 1; }
mkdir -p "$OUT"

if command -v pdflatex >/dev/null 2>&1; then
    PDFLATEX="$(command -v pdflatex)"
elif [ -x "$HOME/.TinyTeX/bin/x86_64-linux/pdflatex" ]; then
    PDFLATEX="$HOME/.TinyTeX/bin/x86_64-linux/pdflatex"
else
    echo "No se encuentra pdflatex. Instala TinyTeX o TeX Live." >&2
    exit 1
fi

cd "$SRC"
for pass in 1 2 3; do
    echo "pdfLaTeX, pasada $pass..."
    "$PDFLATEX" -interaction=nonstopmode -halt-on-error \
        -output-directory "$OUT" memoria.tex >/dev/null || {
        echo "pdfLaTeX falló; revisa $OUT/memoria.log" >&2
        exit 1
    }
done

cp "$OUT/memoria.pdf" "$DEST"
echo "Memoria TFG generada: $DEST"

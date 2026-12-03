#!/bin/sh
# Compila la memoria LaTeX con XeLaTeX.
# Uso (desde cualquier carpeta):  sh informe/build.sh
# Entrada:  informe/latex/main.tex
# Salida:   informe/build/Memoria_Grupo_CBI.pdf
#
# Requiere XeLaTeX (TinyTeX o TeX Live) en el PATH.

set -eu

INFORME="$(cd "$(dirname "$0")" && pwd)"
LATEX="$INFORME/latex"
OUT="$INFORME/build"
MAIN="$LATEX/main.tex"

[ -f "$MAIN" ] || { echo "No se encuentra la fuente LaTeX: $MAIN" >&2; exit 1; }
mkdir -p "$OUT"

# --- Localizar el motor -----------------------------------------------------
if command -v xelatex >/dev/null 2>&1; then
    XELATEX="$(command -v xelatex)"
elif [ -x "$HOME/.TinyTeX/bin/windows/xelatex.exe" ]; then
    XELATEX="$HOME/.TinyTeX/bin/windows/xelatex.exe"
elif [ -x "$HOME/.TinyTeX/bin/x86_64-linux/xelatex" ]; then
    XELATEX="$HOME/.TinyTeX/bin/x86_64-linux/xelatex"
else
    cat >&2 <<'EOF'
No se encuentra xelatex. Instala TinyTeX o TeX Live y asegúrate de que
xelatex está en el PATH:
  https://yihui.org/tinytex/
EOF
    exit 1
fi

# --- Compilar ---------------------------------------------------------------
# Al menos dos pasadas para el índice y las referencias; una tercera solo si
# el log pide volver a compilar.
cd "$LATEX"
PASS=0
while [ "$PASS" -lt 3 ]; do
    PASS=$((PASS + 1))
    echo "XeLaTeX, pasada $PASS..."
    if ! "$XELATEX" -interaction=nonstopmode -halt-on-error \
            -output-directory "$OUT" main.tex >/dev/null 2>&1; then
        echo "--- Últimas líneas de main.log ---" >&2
        tail -n 40 "$OUT/main.log" >&2 || true
        echo "XeLaTeX terminó con error. Revisa $OUT/main.log." >&2
        exit 1
    fi
    if [ "$PASS" -ge 2 ]; then
        if ! grep -Eq 'Rerun to get|Label\(s\) may have changed' "$OUT/main.log"; then
            break
        fi
    fi
done

PDF="$OUT/main.pdf"
[ -f "$PDF" ] || { echo "XeLaTeX no generó el PDF esperado: $PDF" >&2; exit 1; }
cp "$PDF" "$OUT/Memoria_Grupo_CBI.pdf"
rm -f "$PDF"

echo "Memoria generada: $OUT/Memoria_Grupo_CBI.pdf ($PASS pasadas)"

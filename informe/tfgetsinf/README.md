# Memoria con la plantilla tfgetsinf (ETSINF, UPV)

Versión de la memoria adaptada a la clase oficial `tfgetsinf.cls` de la Escuela
Técnica Superior de Ingeniería Informática (UPV). La portada, el resumen en
español, el índice, los capítulos y los apéndices los genera la propia clase.

## Estructura

| Archivo | Contenido |
|---|---|
| `memoria.tex` | Documento principal: preámbulo, datos del trabajo, resúmenes y orden de capítulos |
| `abstract_es.tex` | Resumen en español |
| `capitulos/01_introduccion.tex` … `09_conclusiones.tex` | Capítulos |
| `capitulos/10_referencias.tex` | `thebibliography` con las 18 referencias |
| `capitulos/11_anexos.tex` | Apéndices A–D (se incluyen tras `\APPENDIX`) |
| `figuras/` | Las 16 figuras de la memoria |
| `tfgetsinf.cls`, logotipos y `baseportada.png` | Clase y recursos de la plantilla |

## Compilar

```powershell
.\informe\tfgetsinf\build.ps1
```

```bash
sh informe/tfgetsinf/build.sh
```

Salida: `informe/build/Memoria_Grupo_CBI_tfgetsinf.pdf` (tres pasadas de
`pdflatex`).

La plantilla está pensada para **pdfLaTeX**, no XeLaTeX. Paquetes que pueden
faltar en TinyTeX:

```bash
tlmgr install babel-english babel-spanish babel-catalan algorithms newfloat \
  tocbibind tocloft eso-pic psnfss listings caption titlesec fancyhdr \
  seqsplit ragged2e fvextra xurl enumitem
```

## Particularidades de la adaptación

- Cada capítulo empieza con `\chapter`; la clase numera capítulos y secciones.
  Las referencias del texto (`§5.8`, `capítulo 7`, etc.) siguen siendo válidas
  porque el orden y la numeración coinciden con la memoria original.
- Las figuras conservan la numeración manual (1–16) y usan `\caption*{...}` para
  que la clase no añada un segundo «Figura N:». Por eso no se pide
  `listoffigures`/`listoftables`.
- La memoria incluye solo el resumen en español; el índice se inserta después
  de él.
- La portada usa los datos de `\title`, `\author`, `\tutor` y `\curs`; se
  sobrescriben `\tfgname`, `\authorname`, `\tutorname` y `\titulacioname` para
  que figure «Trabajo en grupo» y el curso GIIROB.
- La fuente para editar sigue siendo `informe/latex/`; si se cambia allí, hay que
  regenerar los capítulos de `informe/tfgetsinf/capitulos/` (cambiar
  `\section`→`\chapter`, `\subsection`→`\section`, `\caption`→`\caption*` y
  símbolos Unicode como `→`/`≥` a modo matemático).

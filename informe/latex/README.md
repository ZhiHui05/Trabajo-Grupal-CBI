# Fuente LaTeX de la memoria

Esta carpeta es la **fuente canónica** del informe. El PDF se compila con
**XeLaTeX** a partir de `main.tex`; los archivos de `informe/secciones/*.md`
se conservan como legado y ya no intervienen en el build.

## Estructura

| Archivo | Contenido |
|---|---|
| `main.tex` | Preámbulo, portada, índice y `\input` de las secciones |
| `00_portada_resumen.tex` | Resumen ejecutivo y abreviaturas |
| `01_introduccion.tex` … `11_anexos.tex` | Cuerpo de cada capítulo |
| `../figuras/` | Figuras referenciadas como `figuras/archivo.png` |
| `../build/` | Salida de compilación (ignorada por Git) |

La portada está definida en `main.tex`. El bloque «Portada» del Markdown
original no se incluye en `00_portada_resumen.tex` para no duplicarla.

## Requisitos

- **XeLaTeX** de TinyTeX o TeX Live, con `fontspec`, `babel-spanish`,
  `geometry`, `booktabs`, `caption`, `fvextra`, `seqsplit`, `ragged2e`,
  `newunicodechar`, `hyperref` y `xurl`.
- La fuente monoespaciada **Consolas** (incluida en Windows). En otros
  sistemas, cambia `\setmonofont{Consolas}` en `main.tex` por una fuente
  monoespaciada disponible (por ejemplo, `DejaVu Sans Mono`).

Si falta un paquete en TinyTeX:

```powershell
tlmgr install fvextra seqsplit ragged2e xurl
```

## Compilar

Desde la raíz del repositorio:

```powershell
.\informe\build.ps1
```

```bash
sh informe/build.sh
```

También se puede compilar a mano desde esta carpeta:

```powershell
cd informe\latex
xelatex -interaction=nonstopmode -output-directory ..\build main.tex
xelatex -interaction=nonstopmode -output-directory ..\build main.tex
```

La salida es `informe/build/Memoria_Grupo_CBI.pdf`.

## Documento único para entrega

`Memoria_Grupo_CBI.tex` contiene el preámbulo y los 12 capítulos en un solo
archivo, sin `\input`. Se compila igual y produce el mismo PDF de 50 páginas:

```powershell
cd informe\latex
xelatex -interaction=nonstopmode Memoria_Grupo_CBI.tex
xelatex -interaction=nonstopmode Memoria_Grupo_CBI.tex
xelatex -interaction=nonstopmode Memoria_Grupo_CBI.tex
```

La tercera pasada es necesaria para que el índice quede estable: si solo se dan
dos, el log avisa de `Label(s) may have changed` y el TOC puede quedar una página
desplazado.

El ZIP `informe/build/Memoria_Grupo_CBI_latex.zip` incluye ese `.tex` y la
carpeta `figuras/`, y compila sin depender de la estructura del repositorio
(`\graphicspath` admite `../figuras/` y `./figuras/`).

La fuente para **editar** sigue siendo la dividida (`main.tex` + `NN_*.tex`).
Si se cambian los capítulos, hay que volver a generar el documento único
inlineando los `\input` de `main.tex`.

## Regenerar los `.tex` desde los Markdown (legado)

Solo si se recupera contenido de los `.md` antiguos:

```powershell
pandoc ..\secciones\NN_archivo.md -f markdown -t latex --wrap=preserve `
  -o NN_archivo.tex
```

Después hay que revisar el resultado: pandoc no conserva los anchos de columna
ajustados a mano ni los cortes de nombres de archivo. La fuente que se entrega
es la de esta carpeta, no el Markdown.

`05_mitre.tex` se regeneró el 03/12/2026 con las capturas de Wireshark y los
anchos de la tabla 5.2 ya aplicados. Si se vuelve a convertir desde el Markdown,
hay que repetir esos ajustes: `\RaggedRight` en las tablas, los anchos de las
tablas 5.2, 5.4, 5.7 y 5.8, y revisar los pies de figura para no duplicarlos.

## Notas de composición

- Los títulos ya llevan su número en el texto (`1. Introducción`, `2.1. …`),
  por eso `secnumdepth` es 0. El índice llega hasta subsección (`tocdepth` 2).
- Los pies de figura manuales (`**Figura N.** …`) ya incluyen el número; por
  eso `caption` usa `labelformat=empty` y no añade «Figura N:».
- Las tablas largas de pandoc usan `longtable` con `booktabs`; en las tablas
  estrechas los nombres de archivo se parten con `seqsplit` para evitar que
  se salgan del margen.
- `\graphicspath{{../}}` permite escribir `figuras/x.png` en el `.tex`
  compilando desde `informe/latex/`.

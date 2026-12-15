# Memoria técnica

La **fuente canónica** del informe es `informe/latex/` y se compila con
**XeLaTeX**. Los archivos de `secciones/*.md` se conservan como **legado**: ya
no intervienen en el build y no deben editarse para entregar.

Existe una versión adaptada a la **plantilla oficial de la ETSINF**
(`tfgetsinf`) en `informe/tfgetsinf/`; ver `informe/tfgetsinf/README.md` y
compilar con `informe/tfgetsinf/build.ps1`.

## Estructura

| Archivo LaTeX | Contenido | Bloque del enunciado |
|---|---|---|
| `latex/main.tex` | Preámbulo, portada, índice y orden de las secciones | — |
| `latex/00_portada_resumen.tex` | Resumen ejecutivo y abreviaturas | — |
| `latex/01_introduccion.tex` | Introducción y objetivos | — |
| `latex/02_escenario.tex` | Descripción del escenario industrial | 4.1 (15 %) |
| `latex/03_despliegue.tex` | Despliegue del laboratorio | 4.2 (25 %) |
| `latex/04_trafico.tex` | Análisis del tráfico | 4.2 (25 %) |
| `latex/05_mitre.tex` | MITRE ATT&CK for ICS | 4.3 (35 %) |
| `latex/06_impacto.tex` | Impacto sobre el proceso | 4.4 (25 %) |
| `latex/07_deteccion_proteccion.tex` | Detección y protección | Introducción del enunciado |
| `latex/08_incidente_real.tex` | Incidente real (máx. 1 página) | 5 (15 %) |
| `latex/09_conclusiones.tex` | Conclusiones | — |
| `latex/10_referencias.tex` | Referencias | — |
| `latex/11_anexos.tex` | Anexos | — |

Los `.md` de `secciones/` mantienen el mismo orden y contenido como
referencia histórica. Si se recupera texto de ellos, hay que pasarlo a mano al
`.tex` correspondiente y volver a compilar.

## Reglas

- Las figuras van en `figuras/` y en LaTeX se citan como
  `\includegraphics{figuras/archivo.png}` (o `figuras/x.png` dentro de un
  bloque generado por pandoc). `main.tex` define `\graphicspath{{../}}`.
- Al citar tráfico, indicad siempre el PCAP y los frames:
  `03_escritura_setpoint.pcapng, frames 42–45`. Esos frames deben aparecer en
  `evidencias/MANIFEST.md`.
- Los pies de figura manuales (`**Figura N.** …`) se mantienen en el `.tex`
  como `\textbf{Figura N.} …`. No añadáis `\caption` a esas figuras: se
  duplicaría el número.
- Las notas en blockquote (`> …`) de la plantilla antigua deben eliminarse del
  `.tex` antes de entregar.

## Generar la memoria

Requiere **XeLaTeX** (TinyTeX o TeX Live) y la fuente **Consolas**. No hace
falta pandoc para el PDF final.

```powershell
.\informe\build.ps1
```

```bash
sh informe/build.sh
```

La salida queda en `informe/build/Memoria_Grupo_CBI.pdf` (ignorada por Git).
El script da al menos dos pasadas de XeLaTeX para resolver el índice y las
referencias, y una tercera si el log lo pide.

Compilación manual equivalente:

```powershell
cd informe\latex
xelatex -interaction=nonstopmode -output-directory ..\build main.tex
xelatex -interaction=nonstopmode -output-directory ..\build main.tex
```

Si falta algún paquete en TinyTeX:

```powershell
tlmgr install fvextra seqsplit ragged2e xurl
```

## Antes de entregar

- [ ] No quedan corchetes `[ ]` ni notas en blockquote.
- [ ] Todos los frames citados existen en el PCAP entregado y están en `evidencias/MANIFEST.md`.
- [ ] Todas las figuras y tablas están numeradas y referenciadas en el texto.
- [ ] La actividad voluntaria ocupa como máximo una página.
- [ ] `TRAZABILIDAD.md` está completo.
- [ ] `informe/build/Memoria_Grupo_CBI.pdf` compila sin avisos «Missing character».

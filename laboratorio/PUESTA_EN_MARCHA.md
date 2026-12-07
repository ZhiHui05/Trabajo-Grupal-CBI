# Puesta en marcha del trabajo

Guía completa para arrancar el laboratorio, generar las evidencias y compilar la
memoria. Todos los comandos del laboratorio se ejecutan desde `laboratorio/`.

> **Uso académico y en red aislada.** El laboratorio es deliberadamente inseguro.
> No lo expongas fuera de Docker ni lo uses contra equipos ajenos.

## Índice

1. [Antes de empezar](#1-antes-de-empezar)
2. [Flujo completo en 10 pasos](#2-flujo-completo-en-10-pasos)
3. [Modo modular](#3-modo-modular)
4. [Modo compose único](#4-modo-compose-único)
5. [Cambiar de modo](#5-cambiar-de-modo)
6. [Evidencias y memoria](#6-evidencias-y-memoria)
7. [Problemas frecuentes](#7-problemas-frecuentes)
8. [Verificación final](#8-verificación-final)
9. [Notas de alcance](#notas-de-alcance)

## 1. Antes de empezar

### 1.1. Requisitos

| Elemento | Mínimo | Para qué |
|---|---|---|
| Docker Desktop (Windows/macOS) o Docker Engine + Compose v2 | 4.x / 2.20+ | Contenedores y red del laboratorio |
| WSL2 (solo Windows) | Ubuntu 22.04 o similar | Ejecutar los scripts `sh` y `docker_composer` |
| RAM libre | 2 GB | Cuatro contenedores ligeros |
| Disco libre | 1 GB | Imágenes, PCAP y PDF |
| Wireshark | 4.x | Analizar los PCAP (opcional para arrancar) |
| XeLaTeX (TinyTeX o TeX Live) | — | Compilar la memoria (solo para el PDF) |
| Python 3 (anfitrión) | 3.x | Ejecutar `detect_modbus.py` (solo biblioteca estándar) |

### 1.2. Comprobar Docker

Con Docker Desktop **abierto y iniciado**:

```powershell
docker version --format 'cliente {{.Client.Version}} / servidor {{.Server.Version}}'
docker compose version
```

**Salida esperada** (ejemplo real del 06/12/2026; la versión exacta cambia con
cada actualización):

```text
$ docker version --format 'cliente {{.Client.Version}} / servidor {{.Server.Version}}'
cliente 29.9.3 / servidor 29.9.3
```

```text
$ docker compose version
Docker Compose version v5.7.1
```

Debe responder el cliente y el servidor. Si solo responde el cliente, el motor
no está arrancado: abre Docker Desktop y espera a que el icono deje de animarse.

En WSL, la distro debe tener activada la integración:

**Docker Desktop → Settings → Resources → WSL Integration → activa tu distro.**

Después, dentro de WSL:

```bash
docker version
```

Si aparece `docker: command not found`, la integración no está activa o la
terminal es anterior al cambio: ciérrala y ábrela de nuevo.

### 1.3. Comprobar Wireshark (opcional)

```powershell
& "$env:ProgramFiles\Wireshark\Wireshark.exe" --version
```

Sirve para abrir los PCAP y, en el modo modular, para la captura en directo.

### 1.4. Comprobar XeLaTeX (solo para el PDF)

```powershell
xelatex --version
```

**Salida esperada** (ejemplo real del 06/12/2026):

```text
$ xelatex --version
XeTeX 3.141592653-2.6-0.999998 (TeX Live 2026)
```

El número exacto depende de la distribución instalada (TinyTeX o TeX Live); lo
que importa es que el comando responda.

Si no está en el `PATH`, el script `informe/build.ps1` busca TinyTeX en
`%APPDATA%\TinyTeX\bin\windows\xelatex.exe`. En WSL, `informe/build.sh` busca
`~/.TinyTeX/bin/x86_64-linux/xelatex` y también
`~/.TinyTeX/bin/windows/xelatex.exe`; si no lo encuentra, compila desde
PowerShell o instala TeX Live en la distro.

### 1.5. Situarse en el repositorio

```powershell
cd D:\Escritorio\CBI\Trabajo_Grupo_CBI
```

```bash
cd /mnt/d/Escritorio/CBI/Trabajo_Grupo_CBI
```

Actualiza antes de trabajar:

```bash
git pull
```

## 2. Flujo completo en 10 pasos

1. Abrir Docker Desktop y comprobar `docker version`.
2. Entrar en `laboratorio/`.
3. Elegir **un** modo: modular (`lab.ps1`/`docker_composer`) o compose único.
4. Arrancar y esperar a que `cbi-plc` esté `healthy`.
5. Capturar la línea base, antes de generar tráfico.
6. Generar tráfico normal con el HMI (opcional pero recomendable; la variante con
   operador da el 01b).
7. Capturar el reconocimiento T0861 mientras se ejecuta `scan_recon.py`.
8. Capturar la escritura no autorizada mientras se ejecuta `attack_write.py`.
9. `cd ..`, copiar los PCAP a `evidencias/pcaps/`, anotarlos en `MANIFEST.md` y
   revisar las alertas con `detect_modbus.py`.
10. Compilar la memoria con `informe/build.ps1` y revisar el PDF.

Tiempo orientativo: 10–15 minutos de laboratorio y 1–2 minutos de compilación.

## 3. Modo modular

**Cuándo usarlo:** captura en directo con Wireshark y control fino de cada
servicio. Cada servicio tiene su propio `compose.yml` y su propia imagen; la red
externa se llama `cbi-modbus-ics`.

> Los ejemplos de estado y de salidas de esta guía se capturaron en el compose
> único. En modular cambian los prefijos de los logs y algunas rutas, pero los
> comandos son equivalentes; no se incluye un `docker compose ps` del modular
> porque no se capturó.

### 3.1. Arrancar

PowerShell:

```powershell
cd D:\Escritorio\CBI\Trabajo_Grupo_CBI\laboratorio
.\lab.ps1 up
.\lab.ps1 status
```

WSL/Linux:

```bash
cd /mnt/d/Escritorio/CBI/Trabajo_Grupo_CBI/laboratorio
./docker_composer up
./docker_composer status
```

Si `./docker_composer` da `Permission denied`, usa `sh docker_composer up`; si
da `set: Illegal option -`, el archivo tiene CRLF: ejecuta `dos2unix
docker_composer` o actualiza el repositorio (ya está corregido en LF).

`up` hace, en este orden: crea la red `cbi-modbus-ics` si no existe, construye y
arranca el PLC, espera a que esté `healthy`, y arranca HMI, captura y atacante.

### 3.2. Comprobar que está sano

```bash
docker inspect --format '{{.State.Health.Status}}' cbi-plc
docker ps --filter "name=cbi-" --format "{{.Names}}\t{{.Status}}"
```

**Salida esperada** (ejemplo real del 06/12/2026):

```text
$ docker inspect --format '{{.State.Health.Status}}' cbi-plc
healthy
```

```text
$ docker ps --filter "name=cbi-" --format "{{.Names}}\t{{.Status}}"
cbi-attacker	Up 55 seconds
cbi-capture	Up 57 seconds
cbi-hmi	Up About a minute
cbi-plc	Up About a minute (healthy)
```

Los tiempos (`Up 55 seconds`, `Up 2 minutes`…) cambian con cada arranque. En el
modular, el PLC publica además `127.0.0.1:15002->15002/tcp` para la captura en
directo con Wireshark.

```bash
docker compose -f plc/compose.yml logs -f plc
```

Detén los logs con `Ctrl+C` (no para el contenedor).

### 3.3. Generar tráfico normal

El servicio `hmi` arranca en modo monitor. Para que escriba consigna, velocidad
y bomba, lanza un segundo HMI en modo operación:

```bash
docker compose -f hmi/compose.yml exec hmi python -m hmi.hmi_client --host plc --operate
```

**Salida esperada** (ejemplo real del 06/12/2026, ya en modo operación):

```text
[HMI] Conectado a plc:502
[HMI] Modo operación: SP=60 %, 1450 rpm, bomba ON
[16:08:59] Nivel= 11.6% Temp=22.5C SP= 60% Bomba=ON  Vel=1450rpm Caudal=  0.0L/min Presion= 0.0bar NivelAlto=NO
[16:09:00] Nivel= 12.4% Temp=22.5C SP= 60% Bomba=ON  Vel=1450rpm Caudal= 60.0L/min Presion= 5.0bar NivelAlto=NO
```

Las dos primeras líneas confirman la conexión y el modo; después va una línea por
segundo. Las horas y los valores (nivel, temperatura, caudal, presión) cambian
en cada ejecución.

Déjalo 30–60 s y deténlo con `Ctrl+C`. El servicio principal sigue leyendo.

### 3.4. Capturar en archivo

```bash
docker compose -f capture/compose.yml exec capture sh /app/capture.sh /captures/01_baseline.pcapng
```

**Salida esperada** (ejemplo real del 06/12/2026; primero los avisos de
`capture.sh` y después la salida de `tcpdump`):

`capture.sh` imprime cuatro líneas `[capture]` con la interfaz, el filtro, el
destino y cómo detener la captura; después arranca `tcpdump`:

```text
tcpdump: listening on eth0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
```

Al detener con `Ctrl+C`, el resumen final (el contador depende de la duración y
del tráfico; en una captura de ~78 s fueron 1330 paquetes, pero la cifra no es
fija):

```text
^C
<n> packets captured
<n> packets received by filter
0 packets dropped by kernel
```

Debe verse `listening on eth0` al empezar y `0 packets dropped by kernel` al
terminar; si no aparece tráfico, revisa la interfaz y el filtro.

Detén con `Ctrl+C`. Los PCAP quedan en `laboratorio/capture/captures/` (Git los
ignora). Para una captura de duración fija:

```bash
docker compose -f capture/compose.yml exec capture timeout 60 sh /app/capture.sh /captures/01_baseline.pcapng
```

### 3.5. Ver el tráfico en directo con Wireshark

El PLC publica el flujo en `127.0.0.1:15002` (se puede cambiar con
`WIRESHARK_STREAM_PORT` antes de arrancar). En una terminal:

```bash
docker compose -f capture/compose.yml exec capture python /app/stream_capture.py
```

En Windows, abre Wireshark conectado a ese flujo:

```powershell
& "$env:ProgramFiles\Wireshark\Wireshark.exe" -k -i "TCP@127.0.0.1:15002" -Y "tcp.port == 502"
```

El flujo en directo no guarda archivo; usa **File > Save As** si quieres
conservarlo. Para las evidencias es más reproducible la captura en archivo.

### 3.6. Atacar y restaurar

```bash
docker compose -f attacker/compose.yml exec attacker python -m attacker.attack_write --host plc --setpoint 95 --pump on --read
docker compose -f attacker/compose.yml exec attacker python -m attacker.attack_write --host plc --setpoint 60 --pump off
```

**Salida esperada** (ejemplo real del 06/12/2026):

```text
[+] FC6 HR2 (40003) = 95 -> WriteRegisterResponse 2 => 95
[+] FC5 CO0 (00001) = True -> WriteCoilResponse(0) => True
[i] Nivel=53.0% Temp=24.6C SP=95% Vel=1450rpm Bomba=ON Caudal=0.0L/min Presion=0.0bar
```

Las dos líneas `[+]` confirman las escrituras de registro y de bobina; la línea
`[i]` es la lectura posterior y cambia con el estado del proceso (nivel,
temperatura, caudal y presión).

El atacante modular **no** incluye `scan_recon.py`; para el reconocimiento T0861
usa el compose único.

### 3.7. Parar

```powershell
.\lab.ps1 down
```

```bash
./docker_composer down
```

`clean` borra además imágenes y la red externa:

```powershell
.\lab.ps1 clean
```

## 4. Modo compose único

**Cuándo usarlo:** trabajo del informe, reconocimiento T0861, detección y
evidencias. Es un único `compose.yml` con una imagen común y `scan_recon.py`
disponible en el atacante.

### 4.1. Arrancar

```powershell
cd D:\Escritorio\CBI\Trabajo_Grupo_CBI\laboratorio
docker compose up -d --build
docker compose ps
```

**Salida esperada** (ejemplo real del 06/12/2026; las edades de la imagen y del
arranque son las que varían):

```text
$ docker compose ps
NAME           IMAGE                     COMMAND                  SERVICE    CREATED      STATUS                   PORTS
cbi-attacker   cbi-modbus-lab-attacker   "sleep infinity"         attacker   9 days ago   Up 4 minutes
cbi-capture    cbi-modbus-lab-capture    "sleep infinity"         capture    9 days ago   Up 4 minutes
cbi-hmi        cbi-modbus-lab-hmi        "python hmi_client.p…"   hmi        9 days ago   Up 4 minutes
cbi-plc        cbi-modbus-lab-plc        "python plc_server.py"   plc        9 days ago   Up 4 minutes (healthy)
```

Deben aparecer los cuatro servicios y `(healthy)` en `plc`; `CREATED` y
`Up …` dependen de cuándo se construyó la imagen y de cuándo se arrancó.

Espera a que `cbi-plc` figure como `healthy` (unos 10–20 s la primera vez, más
si hay que construir la imagen).

```powershell
docker compose logs -f plc
```

### 4.2. Comprobar la conectividad

```powershell
docker compose exec plc python -c "import socket; s=socket.create_connection(('127.0.0.1',502),2); s.close()"
```

**Salida esperada** (ejemplo real del 06/12/2026, con `print` para verlo):

```text
$ docker compose exec plc python -c "import socket; s=socket.create_connection(('127.0.0.1',502),2); s.close(); print('PLC responde')"
PLC responde
```

El comando de arriba, sin `print`, no imprime nada cuando la conexión funciona:
el éxito se ve en que no aparece ninguna traza de error. Añadiendo
`print('PLC responde')` se obtiene la confirmación explícita.

Si no da error, el PLC escucha en el 502.

### 4.3. Generar tráfico normal

```powershell
docker compose exec hmi python hmi_client.py --host plc --operate
```

**Salida esperada** (ejemplo real del 06/12/2026):

```text
[HMI] Conectado a plc:502
[HMI] Modo operación: SP=60 %, 1450 rpm, bomba ON
[16:08:59] Nivel= 11.6% Temp=22.5C SP= 60% Bomba=ON  Vel=1450rpm Caudal=  0.0L/min Presion= 0.0bar NivelAlto=NO
[16:09:00] Nivel= 12.4% Temp=22.5C SP= 60% Bomba=ON  Vel=1450rpm Caudal= 60.0L/min Presion= 5.0bar NivelAlto=NO
```

Las dos primeras líneas confirman la conexión y el modo; después va una línea por
segundo. Las horas y los valores cambian en cada ejecución; el formato coincide
con el de §3.3.

Déjalo 30–60 s; escribe consigna 60 %, velocidad 1450 rpm y bomba ON, y controla
el nivel. Detén con `Ctrl+C`.

### 4.4. Capturar la línea base

En una terminal:

```powershell
docker compose exec plc tcpdump -i eth0 -s 0 -w /app/captures/01_baseline_20261127.pcapng 'tcp port 502'
```

En otra, genera tráfico (paso 4.3) y deja la captura 60–80 s. Detén `tcpdump`
con `Ctrl+C`. Los PCAP quedan en `laboratorio/captures/`.

> El servicio `capture` de este modo comparte la red del **HMI**: ve la vista del
> HMI, pero no el tráfico del atacante. Para las evidencias completas captura en
> el PLC, como arriba.

### 4.5. Capturar el reconocimiento T0861

Terminal A (captura):

```powershell
docker compose exec plc tcpdump -i eth0 -s 0 -w /app/captures/02_reconocimiento_20261127.pcapng 'tcp port 502'
```

Terminal B (ataque):

```powershell
docker compose exec attacker python scan_recon.py --host plc --out-dir /app/captures
```

**Salida esperada** (ejemplo real del 06/12/2026; recortado):

```text
[1] Comprobando plc:502 ...
[+] Puerto 502/tcp abierto (12.0 ms)
[2] Sondeando Unit IDs: 0-5,247
    unit 0   -> excepcion 0x0B (Gateway Target Failed to Respond)
    unit 1   -> responde (HR0=161)
    unit 2   -> excepcion 0x0B (Gateway Target Failed to Respond)
    ...
[+] Unit ID accesible: 1
[3] Leyendo el mapa de registros del unit 1 ...
FC  Dir      Ref      Valor  Variable       Interpretacion
----------------------------------------------------------
3   0        40001    161    LT-101         Nivel; 16.1 %
3   1        40002    248    TT-101         Temperatura; 24.8 C
3   2        40003    60     SP-101         Consigna de nivel; 60.0 %
...
[+] CSV: /app/captures/recon_plc_20261127_161344.csv
[+] Markdown: /app/captures/recon_plc_20261127_161344.md
```

La latencia (`12.0 ms`), los valores de los registros (nivel, temperatura…) y la
marca de fecha/hora del nombre de archivo cambian en cada ejecución; los Unit
IDs, las excepciones `0x0B` y las IPs del laboratorio (`172.28.0.10`, `.11` y
`.66`) son fijos.

Espera a que termine el script y detén la captura con `Ctrl+C`. El script genera
`recon_<host>_<fecha>.csv` y `.md` en `laboratorio/captures/`.

### 4.6. Capturar la escritura no autorizada

Deja el HMI en modo monitor (sin `--operate`) y captura:

```powershell
docker compose exec plc tcpdump -i eth0 -s 0 -w /app/captures/03_escritura_setpoint_20261127.pcapng 'tcp port 502'
```

En otra terminal:

```powershell
docker compose exec attacker python attack_write.py --host plc --setpoint 95 --pump on --read
```

**Salida esperada** (ejemplo real del 06/12/2026):

```text
[+] FC6 HR2 (40003) = 95 -> WriteRegisterResponse 2 => 95
[+] FC5 CO0 (00001) = True -> WriteCoilResponse(0) => True
[i] Nivel=53.0% Temp=24.6C SP=95% Vel=1450rpm Bomba=ON Caudal=0.0L/min Presion=0.0bar
```

Espera a que el nivel supere el 90 % (con ~53 % inicial, unos 45 s; desde el
20 %, ~90 s), comprueba con otra lectura:

```powershell
docker compose exec attacker python attack_write.py --host plc --read
```

La lectura posterior debe mostrar el nivel subiendo y la bomba en marcha:

```text
[i] Nivel=93.8% Temp=23.5C SP=95% Vel=1450rpm Bomba=ON Caudal=60.0L/min Presion=5.0bar
```

Nivel, temperatura, caudal y presión varían; `SP=95` y `Bomba=ON` confirman que
la escritura se aplicó.

Detén la captura y restaura:

```powershell
docker compose exec attacker python attack_write.py --host plc --setpoint 60 --pump off
```

### 4.7. Detección offline

Con los PCAP en el equipo anfitrión:

```powershell
cd ..
python laboratorio\detect_modbus.py evidencias\pcaps\03_escritura_setpoint_20261127.pcapng
Get-ChildItem evidencias\pcaps\*.pcapng | ForEach-Object { python laboratorio\detect_modbus.py $_.FullName }
```

`cd ..` sale de `laboratorio/`, porque todos los comandos del laboratorio se
lanzan desde ahí y los PCAP están en la raíz. PowerShell no expande `*.pcapng`,
así que el segundo comando recorre los archivos con `Get-ChildItem`. `--csv` es
opcional y se aplica a un archivo concreto, por ejemplo
`python laboratorio\detect_modbus.py --csv alertas.csv evidencias\pcaps\03_escritura_setpoint_20261127.pcapng`.

**Salida esperada** (ejemplo real del 06/12/2026; una ejecución por PCAP):

Baseline, sin alertas:

```text
== 01_baseline_20261127.pcapng: 0 alertas
  Resumen: sin alertas
```

Reconocimiento, 8 alertas (recortado):

```text
== 02_reconocimiento_20261127.pcapng: 8 alertas
  ... (recortado)
  Resumen: D3=1, D4=7
```

Escritura, 5 alertas:

```text
== 03_escritura_setpoint_20261127.pcapng: 5 alertas
  #284   16:17:16.664  D3 [T0861/T0842]  172.28.0.66 -> 172.28.0.10  Primer tráfico Modbus de un cliente no inventariado (Write Single Register, unit 1)
  #284   16:17:16.664  D1 [T0836/T0855]  172.28.0.66 -> 172.28.0.10  Write Single Register a la dirección 2 desde host no autorizado
  #284   16:17:16.664  D2 [T0836]  172.28.0.66 -> 172.28.0.10  Consigna HR2 = 95 % fuera de 40–80 %
  #288   16:17:16.665  D1 [T0836/T0855]  172.28.0.66 -> 172.28.0.10  Write Single Coil a la dirección 0 desde host no autorizado
  #765   16:18:03.419  D5 [T0831]  172.28.0.10 -> 172.28.0.11  LS-101 = 1 (nivel alto) con P-101 en marcha
  Resumen: D1=2, D2=1, D3=1, D5=1
```

Los recuentos dependen del tráfico capturado; los números de frame y las marcas
de tiempo cambian con cada ejecución. Las IPs del laboratorio (`172.28.0.10`,
`172.28.0.11` y `172.28.0.66`) son fijas. Con `--csv` —opcional para un archivo
concreto— el script añade `Alertas guardadas en <ruta>` al final.

### 4.8. Parar

```powershell
docker compose down
```

## 5. Cambiar de modo

Los dos modos usan la misma subred (`172.28.0.0/24`) y los mismos nombres de
contenedor, así que **no pueden estar arrancados a la vez**. Secuencia segura:

```powershell
# Del compose único al modular
docker compose down
.\lab.ps1 up
```

```powershell
# Del modular al compose único
.\lab.ps1 down
.\lab.ps1 clean            # o: docker network rm cbi-modbus-ics
docker compose up -d
```

`down` para los contenedores pero **no borra la red externa `cbi-modbus-ics`**;
si sigue creada, el compose único falla al crear su subred (`172.28.0.0/24`
solapada). Por eso hay que usar `clean` o `docker network rm cbi-modbus-ics`
antes de `docker compose up -d`. `clean` borra además las imágenes del modular,
así que la primera construcción del compose único tardará más.

Comprueba siempre antes:

```powershell
docker ps --filter "name=cbi-"
```

## 6. Evidencias y memoria

### 6.1. Guardar las capturas

1. Copia los PCAP que vayas a citar a `evidencias/pcaps/` con el nombre
   `NN_experimento_AAAAMMDD.pcapng`.
2. Añade una fila en `evidencias/MANIFEST.md` con el comando, la fecha, el punto
   de captura, los frames clave y el hash.
3. Calcula el SHA-256 (desde la raíz; si vienes de `laboratorio/`, sube con
   `cd ..`):

```powershell
cd D:\Escritorio\CBI\Trabajo_Grupo_CBI
Get-FileHash evidencias\pcaps\*.pcapng -Algorithm SHA256
```

```bash
cd /mnt/d/Escritorio/CBI/Trabajo_Grupo_CBI
sha256sum evidencias/pcaps/*.pcapng
```

### 6.2. Compilar la memoria

Desde Windows PowerShell (recomendado si TinyTeX está instalado en Windows):

```powershell
cd D:\Escritorio\CBI\Trabajo_Grupo_CBI
.\informe\build.ps1
```

**Salida esperada** (ejemplo real del 06/12/2026):

```text
XeLaTeX, pasada 1...
XeLaTeX, pasada 2...
Memoria generada: D:\Escritorio\CBI\Trabajo_Grupo_CBI\informe\build\Memoria_Grupo_CBI.pdf (2 pasadas)
```

La ruta absoluta depende de dónde esté el repositorio y puede haber una tercera
pasada si el índice lo pide.

El PDF queda en `informe/build/Memoria_Grupo_CBI.pdf`. El script da dos pasadas
(o tres si el índice lo pide).

En WSL/Linux, si XeLaTeX está en el `PATH`:

```bash
sh informe/build.sh
```

Si faltan paquetes LaTeX:

```bash
tlmgr install fvextra seqsplit ragged2e xurl
```

### 6.3. Documento único para entrega

`informe/latex/Memoria_Grupo_CBI.tex` contiene todo el informe en un archivo,
sin `\input`, y compila igual:

```powershell
cd informe\latex
xelatex -interaction=nonstopmode Memoria_Grupo_CBI.tex
xelatex -interaction=nonstopmode Memoria_Grupo_CBI.tex
xelatex -interaction=nonstopmode Memoria_Grupo_CBI.tex
```

La tercera pasada estabiliza el índice; con dos puede quedar desplazado y el log
avisa de `Label(s) may have changed`.

El ZIP `informe/build/Memoria_Grupo_CBI_latex.zip` incluye ese `.tex` y
`figuras/`. **No lo genera `build.ps1`**: es un artefacto manual y opcional. Para
regenerarlo desde la raíz:

```powershell
$stage = "informe\build\latex-entrega"
New-Item -ItemType Directory -Force "$stage\figuras" | Out-Null
Copy-Item informe\latex\Memoria_Grupo_CBI.tex $stage
Copy-Item informe\figuras\*.png "$stage\figuras"
Compress-Archive -Path "$stage\*" -DestinationPath informe\build\Memoria_Grupo_CBI_latex.zip -Force
```

## 7. Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `set: Illegal option -` al ejecutar `sh docker_composer` | El script tiene CRLF (Windows) y dash lee `set -eu\r` | `dos2unix docker_composer` o `git pull` (ya está en LF). |
| `docker: command not found` en WSL | Integración WSL desactivada o terminal antigua | Docker Desktop → Settings → Resources → WSL Integration; reabre la terminal. |
| `permission denied` al usar `docker` en WSL | El usuario no está en el grupo `docker` (Docker Engine, no Desktop) | `sudo usermod -aG docker $USER` y vuelve a iniciar sesión. |
| `docker: command not found` en PowerShell | Terminal abierta antes de instalar Docker | Reabre la terminal o añade `C:\Program Files\Docker\Docker\resources\bin` al `PATH`. |
| `dependency failed to start: container cbi-plc is unhealthy` | El PLC aún arranca o falló un import | `docker compose logs plc`; corrige y `docker compose up -d --build`. |
| PLC en `Restarting` con `ModuleNotFoundError` | El volumen `./:/app` no incluye `plc/` o el import no coincide | Comprueba que `plc_server.py` usa `from plc.process_model import Process` y que el montaje `./:/app` contiene `plc/`; usa `--build` solo si la imagen estaba desactualizada. |
| `Error response from daemon: network cbi-modbus-ics not found` al ejecutar `lab.ps1 up` | El script antiguo aborta por `ErrorActionPreference = Stop` al comprobar si la red existe | Actualiza `lab.ps1` (ya corregido) o crea la red a mano: `docker network create --driver bridge --subnet 172.28.0.0/24 cbi-modbus-ics`. |
| `port is already allocated` o `Address already in use` | El otro modo sigue arrancado o el 15002 está ocupado | Para el otro modo (`docker compose down` o `.\lab.ps1 down`) o cambia `WIRESHARK_STREAM_PORT`. |
| `tcpdump: permission denied` | Faltan capacidades | Captura en `plc` (compose único) o `capture` (modular); ambos tienen `NET_RAW`. |
| No aparece tráfico en el PCAP | Interfaz incorrecta o filtro muy estricto | En el compose único, `docker compose exec plc ip addr`; en modular, `docker compose -f plc/compose.yml exec plc ip addr` (la imagen modular puede no incluir `ip`). Usa `eth0` y `tcp port 502`. |
| El HMI revierte la consigna | Sigue en modo `--operate` | Detén ese proceso; el servicio principal solo monitoriza. |
| Nivel bloqueado al 110 % | El modelo permite desbordamiento | `docker compose restart plc` (modular: `-f plc/compose.yml restart plc`). |
| ARP spoofing no funciona | La red bridge de Docker aísla el ARP | Documéntalo como *técnicamente posible*; usa VMs o un switch con SPAN. |
| `capture` deja de ver tráfico | Se reinició el contenedor cuya red comparte | Modular: `docker compose -f capture/compose.yml up -d --force-recreate capture`. Único: `docker compose restart capture`. |
| `lab.ps1` bloqueado por Execution Policy | Restricción de PowerShell | `powershell -ExecutionPolicy Bypass -File .\lab.ps1 up`. |
| Wireshark no ve el flujo directo | El retransmisor no está iniciado o el puerto está ocupado | Arranca primero `stream_capture.py`; comprueba `127.0.0.1:15002`. |
| `xelatex: command not found` | TinyTeX/TeX Live no está en el `PATH` | Usa `informe\build.ps1` o instala TinyTeX y reabre la terminal. |
| `File ... not found` al compilar | Falta una figura o un paquete LaTeX | Comprueba `informe/figuras/` y ejecuta `tlmgr install <paquete>`. |

## 8. Verificación final

Antes de dar el trabajo por terminado:

- [ ] `docker version` responde cliente y servidor.
- [ ] `cbi-plc` está `healthy` y el HMI muestra lecturas cada segundo.
- [ ] Existen los tres PCAP en `evidencias/pcaps/` (01, 02 y 03) y, si se usa,
      el 01b con operador.
- [ ] Cada PCAP citado tiene fila en `evidencias/MANIFEST.md` con hash y frames.
- [ ] El PDF se genera sin errores y tiene las figuras 1–12.
- [ ] `TRAZABILIDAD.md` no tiene requisitos en `Pendiente`.
- [ ] No quedan `[ ]` ni notas de plantilla en el informe.

## Notas de alcance

El PLC es virtual y el proceso está simulado: no hay PLC físico, red industrial
real, requisitos de tiempo real ni SIS independiente. Las capturas sirven para
comprender y demostrar debilidades de Modbus/TCP y para justificar medidas, no
para certificar una instalación real.

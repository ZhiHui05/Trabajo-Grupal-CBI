# Puesta en marcha del laboratorio

Última actualización: 04/12/2026. Esta guía sustituye a la que apuntaba a
`starter_modbus/` y al montaje antiguo.

Guía para arrancar el laboratorio Modbus/TCP, generar tráfico, capturarlo y
analizarlo. Todos los comandos se ejecutan desde `laboratorio/`.

> **Uso académico y en red aislada.** El laboratorio es deliberadamente inseguro.
> No lo expongas fuera de Docker ni lo uses contra equipos ajenos.

El repositorio tiene **dos modos de despliegue** que comparten la misma subred
(`172.28.0.0/24`); **no los arranques a la vez**:

| Modo | Cuándo usarlo | Arranque |
|---|---|---|
| **Modular** (un Compose por servicio) | Captura en directo con Wireshark y control fino de cada servicio | `.\lab.ps1 up` |
| **Compose único** (`compose.yml`) | Trabajo del informe, reconocimiento T0861 y evidencias | `docker compose up -d --build` |

> En el **modo modular**, los comandos `docker compose` se acompañan de
> `-f <servicio>/compose.yml` (por ejemplo, `-f plc/compose.yml`). En el **modo
> único** se ejecutan sin `-f`.

## Requisitos

- Docker Desktop con backend WSL2 (Windows) o Docker Engine + Compose v2.
- 2 GB de RAM libre y unos 500 MB de disco.
- Wireshark instalado en el equipo anfitrión (solo para analizar o ver en directo).
- Terminal nueva después de instalar Docker, para que `docker` esté en el `PATH`.

Comprueba el motor antes de empezar:

```powershell
docker version
docker compose version
```

## Modo modular

Crea la red externa, arranca el PLC, espera a que esté saludable y levanta HMI,
captura y atacante:

```powershell
cd laboratorio
.\lab.ps1 up
.\lab.ps1 status
```

En Linux, macOS o WSL:

```sh
sh docker_composer up
```

Servicios y direcciones:

| Servicio | Contenedor | IP | Función |
|---|---|---|---|
| `plc` | `cbi-plc` | 172.28.0.10 | PLC virtual Modbus/TCP (puerto 502) |
| `hmi` | `cbi-hmi` | 172.28.0.11 | HMI en modo monitor (lectura cada segundo) |
| `capture` | `cbi-capture` | — | Comparte la red del PLC y captura todo el tráfico |
| `attacker` | `cbi-attacker` | 172.28.0.66 | Contenedor en espera para lanzar los clientes |

```powershell
docker compose -f plc/compose.yml ps
docker compose -f hmi/compose.yml logs -f hmi
```

El PLC debe estar `healthy` antes de continuar:

```powershell
docker inspect --format '{{.State.Health.Status}}' cbi-plc
```

Para generar escrituras legítimas (consigna, velocidad y bomba), ejecuta un
segundo HMI en modo operación dentro del contenedor:

```powershell
docker compose -f hmi/compose.yml exec hmi python -m hmi.hmi_client --host plc --operate
```

Detenlo con `Ctrl+C`; el servicio `hmi` principal sigue en modo monitor.

### Captura en archivo

```powershell
docker compose -f capture/compose.yml exec capture `
  sh /app/capture.sh /captures/01_baseline.pcapng
```

Detén con `Ctrl+C`. Los PCAP quedan en `laboratorio/capture/captures/` (Git los
ignora). Copia a `evidencias/pcaps/` solo los que cites en la memoria.

### Captura en directo con Wireshark

El PLC publica el flujo en `127.0.0.1:15002` (configurable con
`WIRESHARK_STREAM_PORT`). Con el laboratorio arrancado, inicia el retransmisor:

```powershell
docker compose -f capture/compose.yml exec capture python /app/stream_capture.py
```

En otra terminal, abre Wireshark conectado a ese flujo:

```powershell
& "$env:ProgramFiles\Wireshark\Wireshark.exe" -k -i "TCP@127.0.0.1:15002" -Y "tcp.port == 502"
```

El flujo en directo **no guarda archivo**: usa *File > Save As* si quieres
conservarlo. Para las evidencias del informe es más reproducible la captura en
archivo.

### Acciones del atacante (modo modular)

El atacante modular incluye `attack_write.py`, pero **no** `scan_recon.py`:

```powershell
docker compose -f attacker/compose.yml exec attacker `
  python -m attacker.attack_write --host plc --setpoint 95 --pump on --read
```

Restaura el proceso al terminar:

```powershell
docker compose -f attacker/compose.yml exec attacker `
  python -m attacker.attack_write --host plc --setpoint 60 --pump off
```

Para el reconocimiento T0861 usa el compose único (siguiente apartado).

## Modo compose único

Un solo Compose crea la red, la imagen común y los cuatro servicios. Es el modo
usado para las capturas y el reconocimiento del bloque MITRE.

```powershell
cd laboratorio
docker compose up -d --build
docker compose ps
docker compose logs -f plc
```

Espera a que `cbi-plc` aparezca como `healthy`. El HMI arranca en modo monitor.

### Generar tráfico y capturar

```powershell
# Escrituras legítimas del operador (opcional)
docker compose exec hmi python hmi_client.py --host plc --operate

# Captura completa en el PLC (ve HMI y atacante)
docker compose exec plc tcpdump -i eth0 -s 0 `
  -w /app/captures/01_baseline_20261127.pcapng 'tcp port 502'
```

Detén el HMI y `tcpdump` con `Ctrl+C`. Los PCAP quedan en
`laboratorio/captures/`; el contenedor `attacker` monta `./:/app`, así que los
CSV/Markdown de `scan_recon.py` también aparecen en `laboratorio/`.

> El servicio `capture` de este modo comparte la red del **HMI**: ve la vista del
> HMI, pero no el tráfico del atacante. Para las evidencias completas captura en
> el PLC, como en el comando anterior.

### Reconocimiento (T0861)

```powershell
docker compose exec attacker python scan_recon.py --host plc --out-dir /app/captures
```

El script solo lee: sondea Unit IDs, lee HR 0–11, CO/DI/IR y fuerza una
excepción `0x02` en HR 32. Genera `recon_<host>_<fecha>.csv` y `.md`.

### Escritura no autorizada (T0836/T0855)

Deja el HMI en modo monitor (sin `--operate`) para que no revierta el cambio:

```powershell
docker compose exec attacker python attack_write.py --host plc --setpoint 95 --pump on --read
docker compose exec attacker python attack_write.py --host plc --setpoint 60 --pump off
```

### Detección offline

Con los PCAP en el equipo anfitrión, valida las reglas D1–D5 del capítulo 7:

```powershell
python laboratorio/detect_modbus.py evidencias/pcaps/03_escritura_setpoint_20261127.pcapng
python laboratorio/detect_modbus.py --allow 172.28.0.11 --csv alertas.csv evidencias/pcaps/*.pcapng
```

## Evidencias

1. Captura en `laboratorio/captures/` o `laboratorio/capture/captures/`.
2. Copia a `evidencias/pcaps/` con el nombre `NN_experimento_AAAAMMDD.pcapng`.
3. Añade una fila en `evidencias/MANIFEST.md` con comando, fecha, punto de
   captura, frames clave y hash:

```powershell
Get-FileHash evidencias\pcaps\*.pcapng -Algorithm SHA256
```

## Parar y limpiar

Modo modular:

```powershell
.\lab.ps1 down
.\lab.ps1 clean    # además borra imágenes y la red externa
```

Compose único:

```powershell
docker compose down
```

Para reiniciar el proceso simulado (nivel, bomba y consignas vuelven a 20 %,
OFF, 60 % y 1450 rpm) sin tocar las capturas:

```powershell
# Modo único
docker compose restart plc

# Modo modular
docker compose -f plc/compose.yml restart plc
```

## Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `docker: command not found` | Terminal abierta antes de instalar Docker | Cierra y abre la terminal, o añade `C:\Program Files\Docker\Docker\resources\bin` al `PATH`. |
| `dependency failed to start: container cbi-plc is unhealthy` | El PLC aún arranca o falló un import | `docker compose logs plc`; corrige el error y `docker compose up -d --build`. |
| PLC en `Restarting` con `ModuleNotFoundError` | Imagen antigua o import roto | En el compose único, `plc_server.py` debe importar `plc.process_model`; reconstruye con `--build`. |
| `port is already allocated` | Otro stack usa la subred o el 15002 | Para el otro modo (`docker compose down` / `.\lab.ps1 down`) o cambia `WIRESHARK_STREAM_PORT`. |
| `tcpdump: permission denied` | Faltan capacidades | Captura en `plc` (compose único) o `capture` (modular); ambos tienen `NET_RAW`. |
| No aparece tráfico en el PCAP | Interfaz incorrecta o filtro muy estricto | `docker compose exec plc ip addr`; usa `eth0` y `tcp port 502`. |
| El HMI revierte la consigna | Sigue en modo `--operate` | Detén ese proceso; el servicio principal solo monitoriza. |
| Nivel bloqueado al 110 % | El modelo permite desbordamiento | `docker compose restart plc` para reiniciar el proceso. |
| ARP spoofing no funciona | La red bridge de Docker aísla el ARP | Documéntalo como *técnicamente posible*; usa máquinas virtuales o un switch con SPAN para demostrarlo. |
| `capture` deja de ver tráfico | El contenedor cuya red comparte se reinició | Modular: `docker compose -f capture/compose.yml restart capture`. Único: `docker compose restart capture`. |
| `lab.ps1` bloqueado por Execution Policy | Restricción de PowerShell | `powershell -ExecutionPolicy Bypass -File .\lab.ps1 up`. |
| Wireshark no ve el flujo directo | El retransmisor no está iniciado o el puerto está ocupado | Arranca primero `stream_capture.py`; comprueba `127.0.0.1:15002`. |
| El HMI no conecta tras reiniciar el PLC | El proceso HMI perdió la sesión | `docker compose restart hmi` (modular: `-f hmi/compose.yml restart hmi`). |

> En el modo modular, añade `-f <servicio>/compose.yml` a los comandos
> `docker compose` de la tabla anterior.

## Notas de alcance

El PLC es virtual y el proceso está simulado: no hay PLC físico, red industrial
real, requisitos de tiempo real ni SIS independiente. Las capturas sirven para
comprender y demostrar debilidades de Modbus/TCP y para justificar medidas, no
para certificar una instalación real.

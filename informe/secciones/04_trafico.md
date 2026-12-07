# 4. Análisis del tráfico (4.2 — 25 %)

## 4.1. Método de captura

[Explica dónde se capturó, con qué comando, durante cuánto tiempo y en qué condiciones. Si se usó un sidecar, explica por qué y qué limitación tiene.]

```bash
[comando de captura]
```

## 4.2. Participantes

| Rol | IP | MAC | Puerto | Protocolo |
|---|---|---|---|---|
| [PLC] | [172.28.0.10] | [ ] | [502] | [Modbus/TCP] |
| [HMI] | [172.28.0.11] | [ ] | [ ] | [Modbus/TCP] |
| [Atacante] | [172.28.0.66] | [ ] | [ ] | [Modbus/TCP] |

## 4.3. Operaciones representativas

### 4.3.1. Operación A — [Lectura de nivel y temperatura (FC3)]

[Contexto, filtro, frames, bytes, interpretación, implicación de seguridad.]

| Campo | Bytes | Valor | Interpretación |
|---|---|---|---|
| Transaction ID | [ ] | [ ] | [ ] |
| Protocol ID | [ ] | [ ] | [ ] |
| Length | [ ] | [ ] | [ ] |
| Unit ID | [ ] | [ ] | [ ] |
| Function Code | [ ] | [ ] | [ ] |
| Dirección | [ ] | [ ] | [ ] |
| Cantidad/valor | [ ] | [ ] | [ ] |

**Figura 3.** [Captura de Wireshark o flujo de la operación.] [Fuente: elaboración propia.]

La Figura 4 muestra el mismo intercambio en la salida de `tshark` sobre la captura `01`: petición FC3 (frame 1) y respuesta con los cuatro registros de retención (frame 2).

![Figura 4 — Tráfico HMI–PLC: petición y respuesta FC3 (pcap 01, frames 1–2; salida de tshark).](figuras/term_hmi_polling.png)

### 4.3.2. Operación B — [Cambio de consigna (FC6)]

[Contexto, filtro, frames, bytes, interpretación.]

La Figura 5 recoge las tres escrituras legítimas del HMI en `01b`: FC6 sobre HR 2, FC6 sobre HR 3 y FC5 sobre CO 0, cada una con su respuesta favorable.

![Figura 5 — Escrituras legítimas del HMI: FC6 sobre HR 2 y HR 3, y FC5 sobre CO 0 (pcap 01b, frames 264, 268 y 270; salida de tshark).](figuras/term_hmi_writes.png)

### 4.3.3. Operación C — [Escritura no autorizada (FC6 + FC5)]

[Contexto, frames, diferencia de IP, interpretación, efecto en el proceso.]

La Figura 6 presenta la secuencia de ataque desde la salida de `tshark`: FC6 con HR 2 = 95, FC5 con CO 0 = 1 y la lectura FC3 posterior del HMI.

![Figura 6 — Escritura no autorizada desde 172.28.0.66: FC6 con HR 2 = 95, FC5 con CO 0 = 1 y lectura posterior (pcap 03, frames 284, 288 y 291; salida de tshark).](figuras/term_attack.png)

### 4.3.4. Reconocimiento T0861 (conexión del atacante)

Antes de escribir, el atacante ejecuta `scan_recon.py` desde `172.28.0.66`: sondea los Unit IDs, lee HR 0–11 y fuerza una consulta a HR 32. El PLC contesta a los Unit IDs inexistentes con la excepción `0x0B` y a la dirección fuera de bloque con `0x02`. La Figura 7 muestra esa secuencia en la captura `02`.

![Figura 7 — Reconocimiento T0861: sondeo de Unit IDs, petición a HR 32 y excepciones 0x0B/0x02 (pcap 02, frames 300, 302, 397 y 398; salida de tshark).](figuras/term_recon.png)

## 4.4. Variables observadas

| Variable | Dirección | Valor observado | Unidad | Interpretación |
|---|---|---|---|---|
| [Nivel] | [HR 0] | [ ] | [%] | [ ] |
| [Temperatura] | [HR 1] | [ ] | [°C] | [ ] |
| [Consigna] | [HR 2] | [ ] | [%] | [ ] |
| [Bomba] | [CO 0] | [ ] | [0/1] | [ ] |

## 4.5. Mecanismos de seguridad

| Mecanismo | ¿Presente? | Evidencia | Consecuencia |
|---|---|---|---|
| Autenticación | [No] | [ ] | [ ] |
| Autorización | [No] | [ ] | [ ] |
| Cifrado | [No] | [ ] | [ ] |
| Integridad | [No] | [ ] | [ ] |
| Replay | [No] | [ ] | [ ] |
| Auditoría | [No] | [ ] | [ ] |
| Segmentación | [No] | [ ] | [ ] |

## 4.6. Interpretación

[Qué puede hacer un atacante con esta visibilidad. Relaciona con las propiedades de seguridad y con el proceso.]

## 4.7. Limitaciones

- [Punto de captura.]
- [Red plana.]
- [Proceso simulado.]
- [Tráfico de laboratorio, no de planta.]

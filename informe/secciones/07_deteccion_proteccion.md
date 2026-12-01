# 7. Detección y protección

Los capítulos 5 y 6 muestran que el ataque prioritario (S1: escritura de la consigna y de la bomba, T0836/T0855) solo necesita dos condiciones: **alcanzar el puerto 502 del PLC** y que el PLC **no distinga a un cliente legítimo de uno no autorizado**. Este capítulo propone, para un despliegue real del escenario, medidas que eliminen o compensen esas dos condiciones, cómo detectar el ataque cuando las medidas fallen y cómo se ha validado la detección con las capturas del laboratorio.

Las medidas siguen el modelo de **zonas y conductos de IEC 62443-3-2/3-3**. Se citan los requisitos fundamentales (FR) de la norma: FR1 identificación y autenticación, FR2 control de uso, FR3 integridad del sistema, FR4 confidencialidad de los datos, FR5 flujo de datos restringido, FR6 respuesta oportuna a eventos y FR7 disponibilidad de recursos.

## 7.1. Zonas y conductos

En el laboratorio todos los nodos comparten la red plana `ics_net` (§2.6), y por eso el atacante (`172.28.0.66`) llega al PLC igual que el HMI. En una planta real, el mismo proceso se dividiría así:

| Zona | Activos | Función | SL-T | Justificación |
|---|---|---|---|---|
| Z0 — Control | PLC del depósito, instrumentación (`LT-101`, `LS-101`…), bomba `P-101` | Control del proceso | 3 | Una escritura indebida tiene efecto físico (desbordamiento, §6.4) |
| Z0s — Seguridad | SIS independiente con su propio sensor de nivel muy alto | Función de seguridad | 3 | Debe actuar aunque Z0 esté comprometida; no comparte red con Z1 |
| Z1 — Supervisión | HMI/SCADA, historian | Operación y registro | 2 | Manda sobre Z0; su integridad condiciona la del proceso |
| Z2 — Ingeniería | Estación de ingeniería, copias del programa | Mantenimiento y cambios | 2 | Acceso privilegiado, pero temporal y controlado |
| Z3 — Corporativa / remota | Red de oficina, VPN de proveedores | Negocio y soporte | 1–2 | Sin necesidad de hablar Modbus con Z0 |

| Conducto | Origen → Destino | Protocolo | Puerto | Medida |
|---|---|---|---|---|
| C1 | HMI → PLC | Modbus/TCP | 502 | Cortafuegos industrial con DPI Modbus: solo el HMI; FC1–6; solo HR 2–3 y CO 0–1 escribibles; valores en rango |
| C2 | Historian → PLC | Modbus/TCP | 502 | Solo lectura: FC1–4 |
| C3 | Ingeniería → PLC | Modbus/TCP / herramienta del fabricante | 502 | Regla temporal, activada bajo petición, desde *jump host* con MFA |
| C4 | Corporativa → historian | HTTPS | 443 | A través de una DMZ; nada de Corporativa a Z0 |
| C5 | Remota → Z2 | VPN | 443 | MFA, cuenta nominal, sesión grabada |

**Regla base de los conductos:** denegar por defecto y permitir por excepción. Ningún conducto une Z3 con Z0: la red corporativa no necesita, en ningún caso, alcanzar el puerto 502.

## 7.2. Medidas de protección

Las medidas se ordenan por cuánto reducen el riesgo de S1 (§6.5–6.7).

| ID | Medida | FR | Mitiga | Efecto sobre S1 | Validación |
|---|---|---|---|---|---|
| M1 | Segmentación en zonas y cortafuegos industrial entre Z1 y Z0 | FR5 | T0836, T0855, T0842, T0861 | El atacante deja de alcanzar el puerto 502: desaparece la primera condición de §6.3 | Repetir `attack_write.py` desde fuera del conducto: la conexión TCP no se establece (PCAP sin respuesta SYN-ACK) |
| M2 | *Allowlist* de cliente, código de función, dirección y rango (DPI Modbus) | FR5, FR2 | T0836, T0855 | Solo el HMI escribe, y solo en HR 2–3 y CO 0–1; una consigna del 95 % se descarta | FC6 `HR2 = 95` desde `172.28.0.66` y desde el HMI: ambas bloqueadas y registradas |
| M3 | Límites e interbloqueos en el propio PLC | FR3 | T0836, T0831 | El PLC rechaza consignas fuera de 40–80 % y para la bomba con `LS-101 = 1`, sea quien sea el que escriba | Escribir 95 %: el PLC devuelve excepción `0x03` (*Illegal Data Value*) y el nivel no supera el 90 % |
| M4 | SIS independiente (nivel muy alto → paro de bomba / válvula) | FR7, FR3 | T0831, T0836, T0832 | Acota el impacto: aunque la escritura llegue, el desbordamiento no ocurre | Prueba funcional del SIS: con la consigna manipulada, la bomba para antes del 100 % |
| M5 | IDS pasivo con reglas Modbus (puerto espejo en C1) | FR6 | T0836, T0855, T0861, T0830 | No impide el ataque, pero lo detecta en segundos (§7.3) | Validada con las capturas del laboratorio (§7.4) |
| M6 | Acceso remoto e ingeniería con MFA, *jump host* y mínimo privilegio | FR1, FR2 | Acceso inicial | Cierra la vía más habitual de entrada en incidentes reales (Oldsmar, FrostyGoop: cap. 8) | Intento de sesión sin segundo factor rechazado; registro de sesión |
| M7 | Cifrado y autenticación del canal (Modbus/TCP Security sobre TLS, puerto 802, o túnel VPN entre zonas) | FR3, FR4, FR1 | T0842, T0830, T0832 | Impide leer el tráfico y suplantar al HMI o al PLC | Captura en C1: PDU ilegible; cliente sin certificado rechazado |
| M8 | Inventario de activos, *hardening* y no exponer el 502 a Internet | FR1, FR7 | Todas | Reduce la superficie: nada fuera de Z0/Z1 habla Modbus | Escaneo periódico del 502 desde Z3 e Internet sin respuesta |
| M9 | Copias del programa y de las consignas, plan de respuesta, conservación de PCAP y logs | FR6, FR7 | T0836 y recuperación | Permite restaurar la consigna correcta y reconstruir el incidente | Ejercicio de restauración documentado |

**Por qué este orden.** M1 y M2 eliminan la condición de conectividad y la de ausencia de control de acceso. M3 y M4 no dependen de la red: siguen protegiendo el proceso aunque M1 y M2 se salten, por ejemplo desde un HMI comprometido, que M2 sí dejaría escribir. M7 es la solución de fondo, pero muchos PLC heredados no soportan Modbus/TCP Security. Cuando no es viable, se compensa con M1, M2 y M5.

## 7.3. Detección

Las reglas se derivan de lo que las capturas muestran como normal: un único cliente (`172.28.0.11`), un ciclo fijo de FC3/FC4/FC2/FC1 cada segundo, ninguna escritura en monitorización y ninguna excepción (`01_baseline_20261127.pcapng`).

| Regla | Fuente | Lógica | Técnica | Respuesta |
|---|---|---|---|---|
| D1 — Escritura no autorizada | IDS en C1 | FC5/6/15/16 y origen ≠ HMI | T0836 / T0855 | Alarma crítica al operador; bloqueo en el cortafuegos |
| D2 — Valor fuera de rango | IDS o PLC | FC6 a HR 2 con valor fuera de 40–80 %, o HR 3 > 1800 rpm | T0836 | Alarma y verificación de la consigna en campo |
| D3 — Cliente no inventariado | IDS / NetFlow | Cualquier petición Modbus de una IP fuera del inventario | T0861 / T0842 | Investigar el origen |
| D4 — Sondeo | IDS | Respuestas de excepción (`0x02`, `0x0B`) o lecturas unitarias consecutivas | T0861 | Investigar el origen; correlacionar con D3 |
| D5 — Efecto en el proceso | HMI / PLC | `LS-101 = 1` mientras `P-101` sigue en marcha | T0831 | Paro de la bomba (o del SIS) y alarma |
| D6 — Suplantación ARP | IDS / *switch* | Cambio de la MAC asociada a `172.28.0.10` u `172.28.0.11` | T0830 | Alarma; puerto del *switch* bloqueado |
| D7 — Vista falseada | Comparador | Nivel leído por el HMI ≠ nivel del SIS o de un indicador local | T0832 | Pasar a operación local |

D1–D5 se pueden comprobar con las capturas del laboratorio. D6 y D7 se refieren a T0830 y T0832, que no se reprodujeron (§5.6). Se proponen como reglas, pero no se han validado.

En una planta, estas reglas se implementarían en un IDS con analizador Modbus (Zeek o Suricata) o en una sonda OT comercial, alimentados desde un puerto espejo del conducto C1. Las sintaxis concretas dependen de la versión de cada herramienta y no se han probado en este trabajo.

## 7.4. Validación de la detección

Para no limitarse a proponer reglas, se programaron D1–D5 en un detector *offline*, `laboratorio/detect_modbus.py`. Solo usa la biblioteca estándar de Python y numera los frames igual que Wireshark. Se ejecutó sobre las tres capturas del grupo:

```bash
python laboratorio/detect_modbus.py evidencias/pcaps/*.pcapng --csv evidencias/logs/deteccion_alertas_20261201.csv
```

| Captura | Alertas | Frames | Interpretación |
|---|---:|---|---|
| `01_baseline_20261127` | 0 | — | Sin falsos positivos: el tráfico legítimo del HMI no dispara ninguna regla |
| `02_reconocimiento_20261127` | 8 | D3: 300 · D4: 302, 307, 309, 311, 313, 315 (`0x0B`, Unit IDs 0, 2–5 y 247) y 398 (`0x02`, HR 32) | El sondeo de `scan_recon.py` se detecta desde su primera petición |
| `03_escritura_setpoint_20261127` | 5 | D3 y D1: 284 (FC6 HR 2) · D2: 284 (`HR2 = 95`) · D1: 288 (FC5 CO 0) · D5: 765 | La escritura se detecta en la **primera petición**, 47 s antes del nivel alto |

Salida completa: `evidencias/logs/deteccion_20261201.txt` y `deteccion_alertas_20261201.csv`.

El resultado más relevante es la diferencia de tiempos en `03_escritura_setpoint`. D1 y D2 saltan en el frame 284 (16:17:16 UTC), en el instante de la escritura. D5, la única regla que mira el proceso, no salta hasta el frame 765 (16:18:03 UTC), cuando `LS-101` pasa a 1 con el nivel en el 90,6 %. Una detección basada solo en alarmas de proceso habría llegado 47 s tarde. Con la detección en la red, el operador tiene ese margen para parar la bomba antes del rebose, que en el laboratorio llegó al 105 % (frame 954).

| Control | Antes | Después | Evidencia | Estado |
|---|---|---|---|---|
| D1–D5 (IDS) | El ataque no genera ninguna alerta | 13 alertas en los PCAP de ataque, 0 en la línea base | `deteccion_20261201.txt` | **Validado** |
| M2 (*allowlist*) | `HR2 = 95` aceptado (frame 286) | Petición descartada en el conducto | Regla y log del cortafuegos | Propuesto (sin cortafuegos en el laboratorio) |
| M3 (límite en PLC) | El PLC acepta 95 % | Excepción `0x03` | PCAP | Propuesto: requiere modificar `plc_server.py` |
| M4 (SIS) | Nivel 105 % (frame 954), 110 % en el log del PLC | Paro antes del 100 % | Log del SIS | Propuesto |

**Limitaciones de la validación.** El detector analiza capturas ya grabadas: demuestra que las reglas distinguen el ataque del tráfico normal, pero no mide el rendimiento en tiempo real. El rango de 40–80 % para la consigna es un supuesto de operación que el grupo ha fijado para este trabajo; en una planta lo daría el proceso. Por último, D1 confía en la IP de origen, así que un atacante que suplante al HMI (T0830) la evitaría. Por eso D2 y D5, que no dependen del origen, son complementarias.

## 7.5. Riesgo residual y recomendaciones

Con M1–M5 aplicadas, el riesgo de S1 baja de 20 a 6 (§6.7). La probabilidad cae porque el atacante ya no alcanza el PLC ni puede escribir fuera de rango. El impacto queda acotado porque el SIS evita el desbordamiento aunque la escritura llegue. Queda abierto, sobre todo, el riesgo de un **HMI o una estación de ingeniería comprometidos**: son clientes autorizados y M2 no los frena. Contra ese caso protegen M3, M4, M6 y la detección por valor (D2) y por efecto (D5).

Recomendaciones, por prioridad:

1. **No exponer nunca el puerto 502 fuera de la zona de control.** Es la condición que hizo posibles FrostyGoop y el ataque del laboratorio.
2. **Segmentar y filtrar el conducto HMI–PLC** con una *allowlist* de cliente, función, dirección y rango (M1, M2).
3. **Poner límites en el PLC y un SIS independiente** (M3, M4), para que la seguridad del proceso no dependa de la red.
4. **Monitorizar las escrituras Modbus** con reglas como D1–D5, que se han validado con las capturas.
5. **Proteger el acceso remoto y de ingeniería** con MFA y *jump host* (M6). Cifrar con Modbus/TCP Security o VPN donde el equipo lo admita (M7).
6. **Probar periódicamente las medidas** repitiendo los ataques del laboratorio (`scan_recon.py`, `attack_write.py`) y comprobando que se bloquean y se detectan.

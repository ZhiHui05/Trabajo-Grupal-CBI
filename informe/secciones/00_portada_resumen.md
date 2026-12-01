## Portada

**Ciberseguridad Industrial — Curso 2026/27**

**Análisis de ciberseguridad de comunicaciones industriales**

**Escenario:** Modbus/TCP — control de nivel de un depósito

**Grupo:** [nombre del grupo]

**Integrantes:**
- Kai Aoiz Canillas
- Luis Mario Laesa Sunday
- Zhihui Li
- Luis Roberto Quintanilla Torrez

**Profesor:** José Vera Pérez

**Fecha:** [DD/MM/AAAA]

---

## Resumen ejecutivo

Los protocolos industriales como Modbus/TCP se diseñaron para redes cerradas y no autentican, no cifran y no protegen la integridad de los mensajes. Este trabajo evalúa qué significa esa carencia en un proceso concreto y qué medidas la compensan.

**Escenario.** Un PLC virtual (PyModbus) simula el llenado de un depósito: nivel, consigna, bomba, temperatura, caudal, presión y alarma de nivel alto. Un HMI lo supervisa cada segundo por Modbus/TCP (puerto 502). Ambos están en una red Docker aislada (`172.28.0.0/24`), junto con un contenedor atacante (`172.28.0.66`) y un punto de captura.

**Metodología.** Se desplegó el laboratorio y se hicieron tres capturas: línea base, reconocimiento y escritura no autorizada. El tráfico se analizó en Wireshark y las debilidades se relacionaron con MITRE ATT&CK for ICS, distinguiendo entre lo observado, lo posible y lo demostrado. Después se analizó el impacto de la amenaza prioritaria, se propusieron medidas según IEC 62443 y se validaron las reglas de detección sobre los PCAP.

**Hallazgos principales:**

- El tráfico Modbus/TCP viaja en claro y no identifica al cliente: todas las variables del proceso son legibles en la captura (T0842).
- Sin credenciales, un cliente no autorizado descubre el Unit ID, el bloque de direcciones y el significado de los registros (T0861).
- Se demostró una escritura no autorizada: la consigna pasó del 60 % al 95 % (FC6) y la bomba se arrancó (FC5). El nivel llegó al 105 %, con desbordamiento en el modelo (T0836, T0855, T0831).
- El *Adversary-in-the-Middle* (T0830) es técnicamente posible, pero no se reprodujo en la red de Docker, y se declara así.
- Las reglas de detección propuestas no dieron falsos positivos en la línea base y detectaron la escritura en la primera petición, 47 s antes de la alarma de nivel alto.

**Riesgo prioritario.** La escritura no autorizada de la consigna y de la bomba (S1, T0836) solo exige alcanzar el puerto 502 y que no haya control de acceso. Tiene probabilidad alta, impacto físico máximo y riesgo 20 de 25. El incidente FrostyGoop (Lviv, 2024) muestra el mismo patrón en una instalación real.

**Recomendaciones.** (1) Segmentar la red OT y no exponer nunca el puerto 502 fuera de la zona de control. (2) Filtrar el conducto HMI–PLC por cliente, función, dirección y rango. (3) Poner límites de consigna en el PLC y un SIS independiente. (4) Monitorizar las escrituras Modbus con las reglas validadas. Con estas medidas, el riesgo de S1 baja de 20 a 6.

**Limitaciones.** El proceso es simulado y no hay SIS real. El atacante parte de dentro de la red. Solo se ha validado la detección, no el bloqueo, y la captura se hizo desde un punto privilegiado (el PLC).

---


## Abreviaturas

| Sigla | Significado |
|---|---|
| PLC | Programmable Logic Controller |
| HMI | Human-Machine Interface |
| SCADA | Supervisory Control and Data Acquisition |
| SIS | Safety Instrumented System |
| OT | Operational Technology |
| IT | Information Technology |
| FC | Function Code |
| HR | Holding Register |
| IR | Input Register |
| CO | Coil |
| DI | Discrete Input |
| MITM | Adversary-in-the-Middle |
| IDS/IPS | Intrusion Detection/Prevention System |
| DPI | Deep Packet Inspection |
| MFA | Multi-Factor Authentication |
| SL-T | Security Level Target |
| FR | Foundational Requirement |
| DMZ | Demilitarized Zone |
| MBAP | Modbus Application Protocol header |
| PDU | Protocol Data Unit |
| PCAP | Packet Capture |

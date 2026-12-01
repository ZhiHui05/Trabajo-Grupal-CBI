# 1. Introducción y objetivos

## 1.1. Contexto

Los procesos industriales (bombeo de agua, calefacción urbana, plantas químicas o de alimentación) se controlan con PLC supervisados desde un HMI o un SCADA. La comunicación entre ellos usa protocolos industriales como **Modbus/TCP**, diseñados para redes cerradas y de confianza. Por eso, en su forma original, no autentican a quien envía una orden, no cifran los datos y no comprueban su integridad.

Esa suposición de confianza ya no se cumple. Las redes OT se conectan con la red corporativa, con proveedores remotos y, por error, con Internet. En ese contexto, cualquier equipo que alcance el puerto 502 de un PLC puede leer el estado del proceso y cambiar sus consignas. No es una amenaza teórica: en enero de 2024, el malware FrostyGoop usó exactamente esta vía, escribiendo registros Modbus, para dejar sin calefacción a más de 600 edificios de Lviv (capítulo 8).

Este trabajo estudia esa debilidad sobre un caso concreto y reproducible: un depósito con control de nivel por Modbus/TCP.

## 1.2. Objetivo

Desplegar un escenario de comunicación industrial virtualizado basado en Modbus/TCP y hacer una evaluación básica de su ciberseguridad. El trabajo combina la experimentación (captura de tráfico y reproducción de ataques) con el análisis de amenazas según MITRE ATT&CK for ICS, de su impacto sobre el proceso y de las medidas para reducirlo.

## 1.3. Objetivos específicos

1. Describir el proceso, sus variables y cómo las intercambian el PLC y el HMI mediante Modbus/TCP (capítulo 2).
2. Desplegar un laboratorio reproducible con contenedores Docker y una red aislada (capítulo 3).
3. Capturar el tráfico e interpretarlo en Wireshark: participantes, operaciones, variables y ausencia de mecanismos de seguridad (capítulo 4).
4. Relacionar las debilidades con técnicas de MITRE ATT&CK for ICS. Para cada una se distingue entre vulnerabilidad observada, ataque posible y ataque demostrado (capítulo 5).
5. Analizar el impacto de la amenaza prioritaria sobre el proceso y justificar por qué es la prioritaria (capítulo 6).
6. Proponer medidas de protección y de detección, y validar al menos la detección con las capturas (capítulo 7).
7. Contrastar el escenario con un incidente real documentado (capítulo 8).

## 1.4. Alcance y límites

- **Incluido:** protocolo Modbus/TCP; un proceso simulado de llenado de depósito; red Docker aislada (`172.28.0.0/24`) con PLC, HMI, atacante y captura; tres capturas (línea base, reconocimiento y escritura no autorizada); técnicas MITRE asociadas; análisis de impacto; propuesta de controles y validación *offline* de la detección.
- **Excluido:** PLC físico; red de planta real; SIS real; requisitos de tiempo real; auditoría formal IEC 62443; pruebas de denegación de servicio (T0814); ataques fuera del laboratorio.
- **Supuestos:** el atacante ya tiene conectividad con la red del PLC (el acceso inicial no se reproduce); el proceso se rige por el modelo `process_model.py`; las versiones de software están fijadas (Python 3.12, PyModbus 3.7.4, imagen base por *digest*).

> **Aviso ético.** El laboratorio es deliberadamente inseguro y los scripts de ataque se ejecutaron solo dentro de la red aislada del propio grupo, con fines académicos.

## 1.5. Metodología

1. **Definición del escenario.** Elección de Modbus/TCP por ser el protocolo más extendido y el que menos protección incorpora. Diseño del proceso y del mapa de registros.
2. **Despliegue.** PLC, HMI, atacante y captura en contenedores Docker con direcciones fijas y Compose versionado.
3. **Captura.** Tres experimentos con `tcpdump` en el PLC: línea base con el HMI en monitorización, reconocimiento con `scan_recon.py` y escritura no autorizada con `attack_write.py`. Los PCAP se conservan con su hash en `evidencias/MANIFEST.md`.
4. **Análisis del tráfico** en Wireshark, citando siempre el PCAP y los frames.
5. **Investigación de amenazas.** Selección de técnicas de MITRE ATT&CK for ICS a partir del comportamiento observado, no del catálogo.
6. **Impacto.** Escenario de ataque, condiciones, consecuencias y matriz de riesgo.
7. **Controles y validación.** Medidas por zonas y conductos (IEC 62443) y reglas de detección probadas sobre los PCAP con `detect_modbus.py`.

## 1.6. Organización del grupo

| Paquete | Contenido | Responsable | Revisa |
|---|---|---|---|
| A | Despliegue y tráfico (cap. 3–4), capturas y evidencias | Luis Mario Laesa Sunday | Zhihui Li |
| B | MITRE ATT&CK for ICS (cap. 5) y `scan_recon.py` | Zhihui Li | Luis Roberto Quintanilla Torrez |
| C | Escenario e impacto (cap. 2 y 6) | Luis Roberto Quintanilla Torrez | Kai Aoiz Canillas |
| D | Detección y protección, incidente real, introducción, resumen, conclusiones y montaje (cap. 0, 1, 7–9) | Kai Aoiz Canillas | Luis Mario Laesa Sunday |

El trabajo se coordinó en un repositorio Git común. La correspondencia entre cada requisito del enunciado, la sección que lo cubre y su evidencia se mantiene en `TRAZABILIDAD.md`.

# 9. Conclusiones

## 9.1. Qué se ha demostrado

1. **Modbus/TCP no protege la comunicación.** La línea base (`01_baseline_20261127.pcapng`) muestra el ciclo completo de lecturas del HMI con todos los valores del proceso en claro. Ningún campo identifica ni autentica al cliente, y no hay cifrado ni código de integridad.
2. **Cualquier equipo con acceso al puerto 502 puede descubrir el proceso.** Sin credenciales ni documentación, `scan_recon.py` identificó el Unit ID activo, el bloque de direcciones válido y el significado probable de cada registro (`02_reconocimiento`, frames 300–398; T0861).
3. **Cualquier equipo con acceso al puerto 502 puede cambiar el proceso.** Desde `172.28.0.66`, el atacante subió la consigna de nivel del 60 % al 95 % (FC6, frame 284) y arrancó la bomba (FC5, frame 288). El PLC aceptó ambas órdenes como si vinieran del HMI. El nivel superó el 90 % de alarma (frame 765) y llegó al 105 % (frame 954): el desbordamiento quedó demostrado en el modelo (T0836, T0855, T0831).
4. **La amenaza prioritaria es la escritura no autorizada de parámetros (S1).** Es la única con efecto físico demostrado, cierra la cadena de ataque y combina probabilidad alta con impacto máximo (R = 20 de 25).
5. **El ataque es detectable, y antes de que llegue al proceso.** Las reglas de detección propuestas, ejecutadas sobre las tres capturas, no dieron ningún falso positivo en la línea base. Detectaron el reconocimiento desde su primera petición y la escritura en el mismo frame en que se produjo, 47 s antes de que saltara la alarma de nivel alto.

## 9.2. Qué no se ha podido demostrar

- **Adversary-in-the-Middle (T0830) y manipulación de la vista (T0832).** La red *bridge* de Docker no permitió completar el ARP spoofing. Se justifican como técnicamente posibles por el protocolo y la arquitectura, con sus condiciones y evidencias esperadas, pero no se presentan como demostradas.
- **La eficacia de las medidas de protección.** Solo se validó la detección. La *allowlist*, los límites en el PLC y el SIS se proponen junto con el modo de validarlos, pero no se han implementado.
- **El impacto real.** El desbordamiento se observa en un modelo simulado sin SIS. En una planta real, sus consecuencias dependerían del diseño de las capas de seguridad.

## 9.3. Medidas prioritarias

1. No exponer nunca el puerto 502 fuera de la zona de control, y segmentar la red OT en zonas y conductos.
2. Filtrar el conducto HMI–PLC por cliente, función, dirección y rango de valores.
3. Poner límites de consigna e interbloqueos en el PLC y un SIS independiente, para que la seguridad del proceso no dependa de la red.
4. Monitorizar las escrituras Modbus con reglas como las validadas en el capítulo 7.
5. Proteger el acceso remoto y de ingeniería con MFA.

## 9.4. Lección principal

El ataque no necesitó explotar ningún fallo del PLC: bastó con usar el protocolo tal como está diseñado. El caso FrostyGoop (capítulo 8) lo confirma fuera del laboratorio. En Modbus/TCP, **estar en la red equivale a tener permiso para mandar**. Por eso la seguridad tiene que venir de lo que rodea al protocolo: segmentación, filtrado, límites en el controlador, un SIS independiente y monitorización.

## 9.5. Trabajo futuro

- Reproducir T0830/T0832 sobre máquinas virtuales o un *switch* con puerto espejo, con un proxy que reescriba las respuestas FC3.
- Implementar M2 (cortafuegos con *allowlist* Modbus) y M3 (límites en `plc_server.py`), y repetir `attack_write.py` para validar el bloqueo con un PCAP de antes y después.
- Llevar las reglas D1–D5 a un IDS real (Zeek o Suricata) en tiempo real y medir su tasa de falsos positivos con el HMI en modo operación.
- Probar Modbus/TCP Security (TLS) y comparar la captura resultante con la línea base.
- Analizar la denegación de servicio (T0814) y su efecto sobre la disponibilidad del lazo.

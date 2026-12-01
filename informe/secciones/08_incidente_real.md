# 8. Actividad voluntaria: incidente real — FrostyGoop (Lviv, 2024)

## 8.1. Contexto y cronología

Lvivteploenergo es la empresa municipal de calefacción urbana de Lviv (Ucrania) y da servicio a más de 600 edificios de viviendas. Sus sistemas sufrieron un ciberataque el **22–23 de enero de 2024**. En abril, Dragos encontró el malware, al que llamó FrostyGoop. En julio de 2024, tras saber por las autoridades ucranianas que se había usado en Lviv, publicó su análisis. Es el incidente documentado más cercano a este trabajo: **mismo protocolo (Modbus/TCP, puerto 502) y misma técnica (T0836)**.

## 8.2. Vector, acción y consecuencias

Según Dragos y MITRE, el atacante entró probablemente por un **router expuesto a Internet** y abrió túneles L2TP hacia direcciones de Moscú. La red **no estaba segmentada**. FrostyGoop, un ejecutable en Go para Windows, **lee y escribe *holding registers*** con las direcciones y valores que le da un fichero JSON. Con esas escrituras, los controladores ENCO pasaron a dar medidas erróneas y a funcionar mal; además, se rebajó el firmware de algunos equipos. Resultado: más de 600 edificios **casi 48 horas sin calefacción** con temperaturas bajo cero, sin daños físicos documentados.

## 8.3. Relación con el escenario

| Aspecto | FrostyGoop | Laboratorio |
|---|---|---|
| Acción | Escritura de *holding registers* (T0836) | FC6 sobre HR 2, la consigna (T0836) |
| Condición | Red sin segmentar; Modbus sin autenticación | Red plana `ics_net`; Modbus sin autenticación |
| Efecto | Control erróneo y pérdida del servicio | Nivel al 105 %, desbordamiento simulado |
| Diferencia | Acceso remoto real, persistencia | Atacante ya dentro; sin persistencia |

El caso confirma lo que muestra el ataque S1 (§6.3): para causar un impacto real basta con **alcanzar el puerto 502 cuando no hay control de acceso**, sin explotar ningún fallo del equipo. Los detalles sobre ENCO proceden de Dragos y han sido discutidos por otros analistas, por lo que se presentan como atribuidos a esa fuente.

## 8.4. Lecciones

No exponer Modbus ni los routers de gestión a Internet (M8); segmentar y filtrar el conducto hacia los controladores (M1, M2); monitorizar las escrituras Modbus (D1, D2); proteger el acceso remoto con MFA (M6).

**Fuentes:** Dragos, *FrostyGoop ICS Malware Intel Brief* (2024); MITRE ATT&CK, S1165 y C0041; Palo Alto Unit 42 (2024); SANS (2024). Referencias completas en el capítulo 10 [12, 16–18].

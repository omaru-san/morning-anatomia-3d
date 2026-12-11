# Plan de mantención — Kia Morning TA facelift 1.25 MPI manual (2017)

La fuente principal es el manual del propietario del TA. No hay pauta chilena del TA en línea; la de Kia Chile para el JA (generación siguiente, mismo motor G4LA) queda como referencia secundaria.

| Sigla | Fuente | Alcance |
|---|---|---|
| **OM-TA** | [Manual del propietario Kia Morning/Picanto TA 2016 (en_GB)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/index.html), [cap. 7 «Maintenance»](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf) (págs. 7-4 a 7-23 y 7-46) y [cap. 8 «Specifications»](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204024202590_KCV65VQ1.pdf) | **Principal.** Específico del TA. Edición «Europa general» con notas por región; para Chile se leen las de gasolina sin plomo, «Except Europe», y no las de Medio Oriente, Brasil, China o India. Leído el 2026-12-11 desde los PDF. |
| **CL-JA** | [Libreta de Garantía y Mantenimiento Kia Chile, 3 años (diciembre 2020)](https://www.kia.com/content/dam/kwcms/cl/es/files/garantia-kia/Libreta-Garant%C3%ADa-KIA-3a%C3%B1os.pdf), págs. 23-24 «MORNING (JA) — Programa de mantenimiento» | Secundaria: pauta chilena del JA. Tabla transcrita a mano desde imagen. |
| **CL-sev** | [Libreta de Garantía Kia Chile, 5 años](https://www.kia.com/content/dam/kwcms/cl/es/files/garantia-kia/Libreta-Garant%C3%ADa-KIA-5a%C3%B1os.pdf), cap. 4 «Mantenimiento bajo condiciones severas» | Genérica Kia Chile. |

Intervalo base: **cada 15.000 km o 12 meses**, lo que ocurra primero. La pauta del OM-TA llega a 120.000 km; después se repite.

## 1. Uso normal (OM-TA 7-8 a 7-16)

Leyenda: C = cambiar, I = inspeccionar (y corregir, limpiar o cambiar si hace falta).

| Ítem | OM-TA | CL-JA | `id` en parts.json |
|---|---|---|---|
| Aceite de motor y filtro | C cada 15.000 km / 12 meses («Except Middle East, Brazil»). Nivel y fugas cada 500 km | C cada 15.000 km | `lubrication.oil_filter`, `lubrication.drain_plug`, `engine.oil_filler_cap`, `engine.oil_dipstick` |
| Filtro de aire | I cada 15.000 km; C a 45.000 y 90.000 km (45.000 km / 36 meses) | I cada 15.000; C cada 45.000 km | `intake.air_filter` |
| Filtro de polen | C cada 15.000 km / 12 meses (si equipa) | C cada 15.000 km | `hvac.cabin_filter` |
| Compresor y refrigerante de A/C | I cada 15.000 km | — | `hvac.compressor`, `hvac.refrigerant_lines` |
| Batería | I cada 15.000 km | En «niveles» | `electrical.battery`, `electrical.battery_terminals` |
| Flexibles y cañerías de freno | I cada 15.000 km | I cada 15.000 km | `brakes.lines_hoses` |
| Líquido de frenos | I cada 15.000 km. **«Except Europe»: no se cambia**; en Europa, C cada 30.000 km / 24 meses | **C cada 30.000 km** | `brakes.fluid_reservoir` |
| Discos y pastillas | I cada 15.000 km (tambores: sin intervalo propio; el manual explica su revisión en 7-23) | Aseo e I de pastillas y balatas cada 15.000 km | `brakes.*` |
| Escape | I cada 15.000 km | — | `exhaust.*` |
| Rótulas de suspensión | I cada 15.000 km | — | `suspension_front.*.ball_joint` |
| Freno de mano | I cada 15.000 km; carrera 6–8 clics con 20 kg (7-32) | I cada 15.000 km | `brakes.parking_brake` |
| Dirección: cremallera, varillaje y fuelles | I cada 15.000 km | I cada 15.000 km | `steering.rack`, `steering.*.tie_rod_end` |
| Neumáticos: presión y desgaste | I cada 15.000 km | — | `wheels.*.wheel_tire` |
| Rotación de neumáticos | **Cada 12.000 km** o antes si hay desgaste irregular (7-46) | Cada 15.000 km | `wheels.*.wheel_tire` |
| Correa de accesorios | I a 30.000, 60.000, 90.000 y 120.000 km (30.000 km / 24 meses) | I cada 30.000 km | `engine.drive_belt` |
| Palieres y fuelles | I cada 30.000 km / 24 meses | I cada 15.000 km | `axles.*_driveshaft` |
| Filtro de combustible | «Except Europe»: I a 30.000 y 90.000 km; **C a 60.000 y 120.000 km**. Nota *6: libre de mantención, pero cambiar de inmediato si hay síntomas | C cada 60.000 km | `fuel.filter` |
| Cañerías y mangueras de combustible | I a 60.000 y 120.000 km (60.000 km / 48 meses) | I cada 60.000 km | `fuel.lines` |
| Manguera de vapores y tapa de combustible | I a 60.000 y 120.000 km | — | `fuel.filler_neck_cap`, `fuel.evap_canister` |
| Aceite de caja manual | I a 60.000 y 120.000 km | I cada 60.000 km | `transmission.gearbox`, `transmission.fill_drain_plugs` |
| **Holgura de válvulas (gasolina)** | **I a 60.000 y 120.000 km**: ruido excesivo de válvulas o vibración; ajustar si hace falta (nota *5). El texto dice «Every 95,000 km (60,000 miles) or 48 months», que no cuadra con las columnas | Solo motor 1.0 (90.000 km) | `engine.valve_cover` |
| Sistema de refrigeración | I a 60.000 km / 48 meses; luego cada 30.000 km / 24 meses | R a 60.000 y 90.000 km | `cooling.radiator`, `cooling.radiator_cap`, `cooling.hoses`, `cooling.water_pump` |
| Refrigerante | C a 210.000 km / 120 meses; luego cada 30.000 km / 24 meses | Sin cambio hasta 210.000 km | `cooling.coolant_reservoir`, `cooling.radiator` |
| Bujías (sin plomo) | **C cada 160.000 km / 120 meses** | C hasta los 150.000 km | `ignition.spark_plugs` |
| Aditivo de combustible | «Except Europe»: una botella cada 5.000 km o 6 meses, solo si no se usa gasolina de buena calidad y hay problemas (nota *8) | — | — |
| Niveles (revisión de taller) | — (control del propietario) | I en cada visita y a 1.000 km | varios |
| Embrague (cable): prueba y juego libre | — (control del propietario) | I cada 15.000 km | `transmission.clutch`, `transmission.clutch_cable` |
| Alineación | — | R cada 45.000 km | `steering.rack` |
| Emisiones y catalizador (D.S. 211) | — | 45, 60, 75, 90, 105 y 120 mil km | `exhaust.*` |

No están en la pauta del TA: mangueras de vacío y PCV (el manual JA las pedía cada 30.000 km).

## 2. Uso severo (OM-TA 7-19 y 7-20)

| Ítem | Operación | OM-TA | Condiciones | CL-sev |
|---|---|---|---|---|
| Aceite y filtro | C | Cada 7.500 km / 6 meses | A-L | 7.500 km / 6 meses |
| Filtro de aire | C | Más frecuente | C, E | 15.000 km / 12 meses |
| Bujías | C | Más frecuente | A, B, H, I, K | — |
| Aceite de caja manual | C | Cada 120.000 km | A, C, D, E, F, G, H, I, J | 20.000 km / 18 meses |
| Dirección | I | Más frecuente | C, D, E, F, G | 5.000 km / 4 meses |
| Rótulas | I | Más frecuente | C, D, E, F, G | — |
| Discos, pastillas, cálipers | I | Más frecuente | C, D, E, G, H | 5.000 km / 4 meses (pastillas y balatas) |
| Freno de mano | I | Más frecuente | C, D, G, H | — |
| Palieres y fuelles | I | Más frecuente | B, C, D, E, F, G, H, I, J | 5.000 km / 4 meses |
| Filtro de polen | C | Más frecuente | C, E | — |
| Filtro de combustible | C | — | — | 30.000 km / 24 meses |
| Líquido de frenos | C | — | — | 30.000 km / 24 meses |

Condiciones OM-TA: A trayectos cortos repetidos; B ralentí prolongado; C caminos polvorientos o irregulares; D sal u otros corrosivos, o mucho frío; E zonas arenosas; F más del 50 % en tráfico urbano denso con calor sobre 32 °C; G montaña; H remolque; I patrulla, taxi, uso comercial o remolcador; J sobre 170 km/h; K detenciones y partidas frecuentes; L mucho frío.

Única discrepancia entre fuentes aplicables al TA: aceite de caja en uso severo (OM-TA 120.000 km frente a CL-sev 20.000 km / 18 meses).

## 3. Control del propietario (OM-TA 7-4 a 7-6)

Al cargar combustible: aceite, refrigerante, lavaparabrisas, neumáticos bajos, frente del radiador limpio. Al manejar: ruidos de escape, dirección, frenos, operación de la caja y del embrague, freno de mano, fugas. Al menos una vez al mes: refrigerante, todas las luces, presión de los neumáticos incluido el repuesto. Dos veces al año: mangueras de radiador, calefacción y A/C; lavaparabrisas y plumillas; alineación de faros; escape; cinturones; desgaste de neumáticos y tuercas. Una vez al año: drenajes de carrocería, lubricar bisagras y cerraduras, A/C, limpiar batería y bornes, nivel de líquido de frenos.

Fusibles: sin intervalo (7-54). La cadena de distribución (`engine.timing_chain`) no tiene reemplazo programado.

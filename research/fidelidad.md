# Fidelidad del modelo 3D: Kia Morning 2017 "EX 1.2 5MT SPORT" (código KIA 1743)

Investigación del 2026-12-10. Coordenadas en metros con el sistema de `model/layout.py`: x hacia atrás desde el parachoques, y desde el costado izquierdo (conductor) hacia el derecho, z desde el suelo. "Izquierda" y "derecha" son siempre las del auto. En una foto tomada de frente, la izquierda del auto aparece a la derecha de la imagen.

Confianza:
- **alta**: fuente primaria del JA, es decir, el manual del propietario o el manual de taller.
- **media**: fuente secundaria, o un modelo hermano con el mismo motor Kappa (Picanto TA, Hyundai i10 o Grand i10).
- **baja**: inferencia.

Las posiciones del modelo citadas abajo salen de las cajas envolventes reales del archivo `model/out/morning_ja.blend`.

## 0. Advertencia: ¿es de verdad un JA?

**Ninguna fuente muestra una versión "Sport" en la gama JA chilena.**

- **Gama JA vendida en Chile en 2017-2018:** LX 1.0, EX 1.2 ABS AC, EX Full y GT Line. Fuentes:
  - [Autocosmos, marzo 2017](https://noticias.autocosmos.cl/2017/03/16/kia-morning-2017-hace-su-debut-regional-en-chile)
  - [Autocosmos, test 2018](https://noticias.autocosmos.cl/2017/09/05/test-drive-kia-morning-2018)
  - [La Tercera MT](https://www.latercera.com/mtonline/noticia/el-nuevo-kia-morning-aterriza-en-nuestro-pais/352442-2/)
- **"Sport" era el tope de gama del Morning TA** (2.ª generación, 2011-2017). Llevaba sunroof eléctrico, llantas de aleación aro 14, neblineros e interior rojo. Fuentes:
  - [Racing5, lanzamiento 2011](https://www.racing5.cl/kia-morning-el-citycar-con-estilo/)
  - [Racing5, facelift 2015](https://www.racing5.cl/lanzamiento-kia-le-inyecta-vida-al-morning-para-el-2015/)
- **Chileautos** lista "EX Sport" para los años 2015, 2016 y 2017, junto a "EX Non Stop", que también es TA. Para 2018 ya no aparece ([índice de precios Chileautos](https://www.chileautos.cl/kia/morning/precio/)).
- **La tasación fiscal 2017** (replicada por [Autofact](https://www.autofact.cl/valor-comercial-autos/kia/morning/2017)) trae "1.2 EX SPORT 4X2 HB MT 5P" en la misma lista que versiones TA ("EX DAB MT", "NON STOP") y JA ("EX ABS AC 5MT", "EX FULL", "GT LINE"). No pude abrir la página yo mismo (HTTP 403); lo informó un subagente a partir de la página.
- **Los avisos de "Ex 1.2 Mt Sport"** aparecen en autos 2013, 2014 y 2017. Ejemplo: [MercadoLibre, Morning 2013 Ex 1.2 Mt Sport](https://auto.mercadolibre.cl/MLC-2438496065-kia-morning-ex-12-mt-sport-_JM).
- **El código numérico de versión** sigue el formato de la red Kia: Rosselot publicó un "Morning Ex 1.2 5mt Sport Euro V – 1559" del año 2015. No encontré "1743" publicado en ninguna parte.

**Conclusión (confianza media):** lo más probable es que un "EX 1.2 5MT SPORT" año 2017 sea un **Morning TA facelift inscrito como año-modelo 2017**, no un JA.

Lo que no cambia entre ambas generaciones:
- El motor es el mismo: Kappa 1.25 MPI **G4LA**, con caja de 5 marchas y embrague por cable.
- La disposición del motor coincide: admisión delante, escape detrás, caja a la izquierda y distribución a la derecha.

Lo que sí cambia:
- La carrocería y la distancia entre ejes: 2.385 mm en el TA y 2.400 mm en el JA.
- La posición de la caja del filtro de aire y del depósito de refrigerante (ver la foto del TA en `ref_vano/commons_2016_Morning_TA_kappa.jpg`).
- El equipamiento.

**Cómo verificarlo en el auto:**
- Mirar el carácter 4-5 del VIN, que trae el código de modelo.
- El TA lleva radio 1-DIN con CD en la consola.
- El JA lleva una pantalla o radio "flotante" sobre las salidas de aire centrales.

Todo lo que sigue asume un JA, como pide el encargo. Las diferencias del TA se marcan donde importan.

## 1. Disposición del vano motor

| Pregunta | Respuesta | Fuente | Confianza |
|---|---|---|---|
| ¿Escape delante y admisión detrás? | **Al revés: la admisión va delante**, con el múltiple de plástico, el riel y los inyectores mirando al radiador. **El escape va detrás**, mirando al cortafuego: el múltiple con su pantalla térmica y el catalizador acoplado bajan por detrás del bloque hacia el túnel. | Manual de taller JA: la sonda O2 delantera queda arriba-atrás, junto al cortafuego ([HO2S, kpicanto](https://www.kpicanto.com/kia_picanto_ja_engine_control_system-444.html)), y la barra antitorsión se saca después del tubo delantero de escape ([Engine Mounting](https://www.kpicanto.com/kia_picanto_ja_engine_mounting-399.html)). Fotos de Kappa 1.2 MPI con volante a la izquierda, donde los runners y el riel se ven delante: `ref_vano/commons_Hyundai_12Kappa.jpg`, `commons_GrandI10_2021_12_kappa.jpg` y Morning TA `commons_2016_Morning_TA_kappa.jpg` ([Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2018_Kia_Picanto_GT-Line_S_-_Engine_1.jpg)). | alta para la orientación del motor Kappa; media para el detalle de los tubos del MPI, porque las fotos del taller JA son del 1.0 T-GDi |
| ¿Caja del filtro encima del motor? | **Sí.** Es la tapa grande "DOHC / AIR CLEANER" que va sobre la tapa de válvulas. El ducto de toma sube desde la parte delantera derecha hasta la esquina trasera derecha de la caja. Del extremo delantero izquierdo de la caja sale un codo de goma que baja al cuerpo de aceleración. **En el TA, en cambio, la caja va al lado del motor, hacia la batería.** | Manual del propietario JA, ítem 4 de "Engine compartment", figura 1.2 MPI con volante a la izquierda: [t00590](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00590.html), guardada como `ref_vano/manual_engine_compartment.jpg`. Foto JA en `commons_2018_Picanto_JA_GTLineS_engine.jpg`. | alta |
| Caja de cambios | Lado **izquierdo** (conductor), bajo la batería. | [Engine Mounting](https://www.kpicanto.com/kia_picanto_ja_engine_mounting-399.html) | alta |
| Distribución y correa de accesorios | Lado **derecho** (copiloto). La correa se ve desde el paso de rueda derecho, quitando la tapa lateral. | [Drive belt](https://www.kpicanto.com/kia_picanto_ja_drive_belt-394.html), [Water pump](https://www.kpicanto.com/kia_picanto_ja_water_pump-378.html) | alta |

**Impacto en el modelo:** `layout.INTERFACES` tiene `exhaust_ports.x = 0.570` (delante) e `intake_ports.x = 0.796` (detrás). Hay que **intercambiarlos**. Eso arrastra a todas las piezas que cuelgan de ellos:
- múltiples de escape y admisión, catalizador, tubo delantero y sondas O2;
- plenum, riel e inyectores, cuerpo de aceleración y TPS;
- sensor MAP, válvula de purga y la toma de vacío del servo;
- recorrido de los ductos y del PCV.

## 2. Ubicaciones

**Figura de referencia:** `ref_vano/manual_engine_compartment.jpg`, figura OJAPE073053L0 del manual del propietario JA (1.2 MPI, volante a la izquierda). Sus ítems: 1 refrigerante, 2 tapa de aceite, 3 líquido de frenos, 4 filtro de aire, 5 fusibles, 6 y 7 bornes de la batería, 8 varilla, 9 tapa del radiador, 10 lavaparabrisas, 11 varilla de ATF (solo caja automática).

| Pieza | Ubicación real | Fuente | Confianza | ¿El modelo está bien? |
|---|---|---|---|---|
| Batería | Adelante a la izquierda, sobre la caja de cambios, delante y hacia adentro de la torre del amortiguador izquierdo | Ítems 6 y 7 del manual; [Battery](https://www.kpicanto.com/kia_picanto_ja_battery-422.html) | alta | Sí (x 0.46–0.66, y 0.34–0.58) |
| Depósito de expansión del refrigerante | **Lado derecho**, junto a la torre del amortiguador derecho y por delante de ella, alto | Ítem 1 del manual; foto JA | alta | **No**: está a la izquierda (0.38, 0.445) |
| Tapa del radiador | Travesaño delantero, a la izquierda, delante de la batería | Ítem 9 | alta | Sí |
| Lavaparabrisas | Boca de llenado (tapa azul) en la esquina delantera derecha. El depósito baja dentro del guardabarros derecho | Ítem 10; [Washer fluid](https://www.kpicanto.com/kia_picanto_ja_washer_fluid-265.html) | alta para la boca; media para el depósito | Sí |
| Caja de fusibles del vano | Esquina delantera izquierda, **por fuera de la batería** (entre la batería y el guardabarros), delante de la torre izquierda | Ítem 5; [Fuses and Relays](https://www.kpicanto.com/kia_picanto_ja_fuses_and_relays-711.html) | alta | **No**: está atrás junto al cortafuego (x 0.84–0.97) |
| ECM | En el vano, **detrás de la batería**, bajo la rejilla del torpedo, por fuera del depósito de frenos | [Foto "ECM" del taller JA](https://www.kpicanto.com/kia_picanto_ja_engine_control_system-444.html) (`sm_JA_loc_ECM.png`; el auto de la foto es T-GDi, pero el ECM está en la misma posición); foto JA | alta | **No**: está entre la batería y el motor (0.57, 0.60) |
| Bomba de freno, servo y depósito | Cortafuego, lado izquierdo, detrás y hacia adentro de la batería. El depósito queda arriba (tapa "DOT3 OR 4") | Ítem 3; [Master Cylinder](https://www.kpicanto.com/kia_picanto_ja_master_cylinder-563.html) | alta | Sí |
| ¿El depósito alimenta también el embrague? | **No en el 1.2 MPI**: el embrague es de cable. Solo el 1.0 T-GDi es hidráulico | [Clutch System](https://www.kpicanto.com/kia_picanto_ja_clutch_system-489.html) | alta | **No**: el modelo tiene mando hidráulico |
| Módulo ABS (HECU) | Detrás del motor, en la zona trasera derecha, bajo la esquina trasera de la caja del filtro, junto a las cañerías del A/C y al soporte de la válvula OCV. Para sacarlo hay que quitar la caja del filtro | [ABS Control Unit](https://www.kpicanto.com/kia_picanto_ja_abs_control_unit-572.html), `sm_JA_ABS_location.png` | media (el lado se infiere de las cañerías de A/C que aparecen en la foto) | Casi: (0.88, 1.29); conviene acercarlo hacia el centro |
| Alternador | Cara delantera, extremo derecho, arriba, bajo el múltiple de admisión | [Alternator](https://www.kpicanto.com/kia_picanto_ja_alternator-420.html), `sm_JA_drive_belt_layout.png` | alta | Sí |
| Compresor A/C | Cara delantera, extremo derecho, abajo, bajo el alternador | [Drive belt](https://www.kpicanto.com/kia_picanto_ja_drive_belt-394.html) | media (foto T-GDi, mismo bloque) | Sí |
| Motor de partida | Cara delantera (lado admisión), en la campana de la caja, bajo el múltiple de admisión | [Starter](https://www.kpicanto.com/kia_picanto_ja_starter-428.html) | media | Sí |
| Bomba de agua | Extremo derecho, movida por la correa, con su polea entre la del cigüeñal y la del alternador | [Water pump](https://www.kpicanto.com/kia_picanto_ja_water_pump-378.html) | alta | Sí |
| Termostato | En la **entrada de agua** (water inlet fitting): cara delantera del bloque, extremo derecho, entre el alternador y el compresor. En el extremo izquierdo de la culata va la carcasa de **salida** (water temperature control assembly) con el sensor ECT | [Thermostat](https://www.kpicanto.com/kia_picanto_ja_thermostat-380.html) (`sm_JA_thermostat_water_inlet.png`), [WTCA](https://www.kpicanto.com/kia_picanto_ja_water_temperature_control_assembly-379.html) | media (fotos T-GDi) | Parcial: lo que el modelo tiene a la izquierda corresponde a la salida de agua, no al termostato |
| Filtro de aceite | Roscado en la cara delantera del bloque, abajo, **hacia el centro respecto del compresor** (extremo derecho, no izquierdo) | [Engine Oil](https://www.kpicanto.com/kia_picanto_ja_engine_oil-408.html), `sm_JA_thermostat_water_inlet.png` (filtro azul abajo a la derecha) | media | Parcial: cara delantera correcta, pero está en y=0.77 (extremo izquierdo) |
| Varilla de aceite (manija amarilla) | **Delante** del motor, mitad derecha, sobre el alternador | Ítem 8; fotos JA e i10 | alta | **No**: está detrás (0.82, 1.08) |
| Tapa de llenado de aceite | Tapa de válvulas, extremo derecho, asomando por delante de la caja del filtro | Ítem 2 | alta | Sí |
| Bobinas | Una por cilindro, sobre la culata, bajo la caja del filtro | [Ignition Coil](https://www.kpicanto.com/kia_picanto_ja_ignition_coil-425.html) | alta | Sí |
| Válvulas OCV del CVVT | Admisión: cara delantera de la culata, extremo derecho. Escape: cara trasera, extremo derecho (el G4LA es D-CVVT según la ficha de Australia) | [CVVT OCV](https://www.kpicanto.com/kia_picanto_ja_cvvt_oil_control_valve_ocv_-461.html) | media | Parcial: solo modela la de admisión |
| Soportes del motor | **3**: soporte del motor en el larguero derecho; soporte de la caja en el larguero izquierdo, bajo la batería; barra antitorsión (roll rod) abajo, al travesaño **trasero** del subchasis | [Engine Mounting](https://www.kpicanto.com/kia_picanto_ja_engine_mounting-399.html), `sm_JA_engine_mounting_components.png` | alta | Sí |
| Válvula de purga (PCSV) | "Installed on the surge tank": sobre el plenum de admisión, delante, bajo la caja del filtro | [PCSV](https://www.kpicanto.com/kia_picanto_ja_purge_control_solenoid_valve_pcsv_-461.html) | media | **No**: está atrás a la derecha (0.93, 1.13) |
| Sensor MAP/IAT | En el plenum de admisión, delante | [MAPS](https://www.kpicanto.com/kia_picanto_ja_manifold_absolute_pressure_sensor_maps_-447.html) | media | **No**: está detrás |
| Cuerpo de aceleración | Extremo **izquierdo** del plenum, cara delantera, al lado de la batería | Fotos i10 y TA; ítem 4 del manual | media | **No**: está atrás a la izquierda (0.89, 0.69) |
| Canister EVAP | **Sobre el estanque**, junto a la tapa de la bomba. Sale con el estanque | [Fuel Delivery](https://www.kpicanto.com/kia_picanto_ja_fuel_delivery_system-478.html), [EVAP](https://www.kpicanto.com/kia_picanto_ja_evaporative_emission_control_system-435.html) | alta | No: está al costado derecho del estanque |
| Filtro de combustible | **Dentro del estanque, integrado al módulo de la bomba**; "lifetime", sin cambio periódico | [Manual: explicación](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00602.html), [Fuel Filter](https://www.kpicanto.com/kia_picanto_ja_fuel_filter-481.html) | alta | Casi: está como pieza aparte; debe quedar dentro del módulo |
| Bomba de combustible | Se accede bajo el cojín del asiento trasero, por una tapa de servicio | [Fuel Pump](https://www.kpicanto.com/kia_picanto_ja_fuel_pump-480.html) | alta | Sí |
| Boca de llenado de combustible | **Lado izquierdo**, aleta trasera. La palanca de apertura va en el piso junto al asiento del conductor | [Manual: Fuel filler door](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00140.html); foto de un Morning 1.2 EX 2017 chileno [lado izquierdo](https://commons.wikimedia.org/wiki/File:Kia_Morning_1.2_EX_2017_(36099775943).jpg) y [lado derecho sin tapa](https://commons.wikimedia.org/wiki/File:Kia_Morning_1.2_EX_2017_(43126176880).jpg) | alta | Sí |
| Silenciador y salida de escape | El sistema tiene silenciador delantero, catalizador y silenciador trasero transversal. Salida simple, oculta bajo el parachoques; probablemente al **lado izquierdo** (en fotos del lado derecho de JA base no se ve ninguna salida). La doble salida es del GT Line | [Muffler](https://www.kpicanto.com/kia_picanto_ja_muffler-406.html) | **baja** | El modelo sale por la derecha (y≈1.16); queda sin confirmar |
| Rueda de repuesto y gata | Bajo la tapa del piso del maletero; la rueda va fija con un perno mariposa central. Según versión, rueda temporal T115/70D15 o kit de reparación | [Jack and tools](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00562.html), [Spare](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00563.html) | alta para la ubicación; no se sabe si el auto chileno trae rueda o kit | Sí |
| Filtro de polen | Detrás de la guantera: se abre, se baja apretando los dos costados y se quita la tapa del filtro | [Manual t00624](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00624.html) | alta | Sí |
| Puerto OBD-II | Bajo el tablero, lado conductor, a la izquierda de la columna | [Klavkarr](https://www.klavkarr.com/location-plug-connector-obd/Kia-picanto-3) | media | Sí |
| Panel de fusibles interior | Parte baja del tablero, a la izquierda de la columna (bolster del conductor), tras una tapa | [Manual t00647](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00647.html), [t00648](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00648.html) | alta | Sí |
| BCM | Módulo **separado** del panel de fusibles, detrás del panel inferior del tablero, lado conductor, junto a la columna. Las versiones sin BCM llevan un SLU en el mismo lugar | [BCM](https://www.kpicanto.com/kia_picanto_ja_body_control_module_bcm_-703.html) | alta | Sí |
| Unidad SRS (SRSCM) | Bajo la consola central, sobre el túnel | [SRSCM](https://www.kpicanto.com/kia_picanto_ja_srs_control_module_srscm_-545.html) | alta | Sí |

## 3. Mecánica

| Pregunta | Respuesta | Fuente | Confianza |
|---|---|---|---|
| Embrague | **Por cable** en el Kappa 1.0 MPI y en el **1.2 MPI**. Lleva horquilla, palanca y rodamiento de empuje; disco de Ø190 × 130 mm. Solo el 1.0 T-GDi es hidráulico. **No hay bomba de embrague ni bombín**, ni externo ni concéntrico. | [Clutch System](https://www.kpicanto.com/kia_picanto_ja_clutch_system-489.html), [Release fork](https://www.kpicanto.com/kia_picanto_ja_clutch_release_fork_and_clutch_release_bearing-500.html) | alta |
| Dirección asistida | **Motor en la columna (C-MDPS)**, junto con su ECU, bajo el tablero; los sensores de torque y ángulo van dentro de la columna. | [MDPS](https://www.kpicanto.com/kia_picanto_ja_motor_driven_power_steering-537.html) | alta |
| Freno trasero de la EX chilena 2017 | **Sin confirmar.** El JA existe con tambor (zapatas 58350-G6A00) y con disco (pastillas 58302-G6A10). En Australia y Malasia el 1.25 lleva disco. Avisos y fuentes de terceros chilenas dicen tambor para la EX. Si el auto es TA, es tambor (confianza media). | [Ficha JA Malasia](https://www.kia.com/content/dam/kwcms/my/en/files/Specification/JA.pdf), [aviso Autocosmos EX 1.2](https://www.autocosmos.cl/auto/usado/kia/morning/ex-12l/b37788acb4894e68aec66b1a9bb5023a) | baja-media para tambor |
| Llanta y neumático | **JA EX 1.2:** 175/65R14 en llanta de acero 5.5J × 14 con tapa (la EX Full trae aleación 14; el GT Line, aleación 15 con 185/55R15). **TA EX Sport:** aleación 14, neumático probable 165/60R14 (sin confirmar). | [Ficha Kia Chile](https://www.kia.com/content/dam/kwcms/cl/es/files/fichas-tecnicas/FichasTecnicas/Ficha-T%C3%A9cnica-Morning-C%20(2).pdf), [Autocosmos marzo 2017](https://noticias.autocosmos.cl/2017/03/16/kia-morning-2017-hace-su-debut-regional-en-chile), [Racing5 2015](https://www.racing5.cl/lanzamiento-kia-le-inyecta-vida-al-morning-para-el-2015/) | media para JA; baja para TA |
| Taqués | **Mecánicos**, de copa con suplemento integrado (MLA), no hidráulicos. El manual de taller JA lo muestra para el Kappa de 3 cilindros; la pauta no pide revisar la holgura en el 1.2 MPI. Calibre del G4LA sin confirmar. | [Cylinder Head](https://www.kpicanto.com/kia_picanto_ja_cylinder_head-392.html) | media |
| Bomba de aceite | Integrada a la tapa de distribución, que se vende como conjunto "timing chain cover & oil pump". Eso indica que la mueve directamente el cigüeñal, no una cadena. | [Timing chain cover & oil pump](https://www.kpicanto.com/kia_picanto_ja_timing_chain_cover_amp_oil_pump_assembly-416.html) | media |

## 4. Equipamiento

**Si es un JA EX 1.2 ABS AC 5MT (2017):**
- 2 airbags frontales y ABS con EBD; **sin ESC**.
- A/C, espejos con intermitente, neblineros, sensor de retroceso.
- Radio MP3/USB/Bluetooth con controles al volante, **sin pantalla táctil de 7"**.
- Cierre centralizado y alzavidrios en las 4 puertas.
- Llanta de acero de 14" con tapa.
- **Sin cámara de retroceso y sin sunroof**: ambos son del GT Line.

Fuentes: [Autocosmos marzo 2017](https://noticias.autocosmos.cl/2017/03/16/kia-morning-2017-hace-su-debut-regional-en-chile) y [ficha Kia Chile](https://www.kia.com/content/dam/kwcms/cl/es/files/fichas-tecnicas/FichasTecnicas/Ficha-T%C3%A9cnica-Morning-C%20(2).pdf). Confianza media.

**Si es un TA EX Sport (lo más probable por el nombre):**
- 2 airbags frontales y ABS; sin ESC.
- **Sunroof eléctrico**, neblineros, aleación de 14".
- Radio 1-DIN CD/MP3/USB/Bluetooth.
- Interior rojo deportivo y pedales de aluminio.
- A/C, cierre centralizado, alzavidrios en las 4 puertas, espejos eléctricos.
- Sin cámara.

Fuentes: Racing5 [2011](https://www.racing5.cl/kia-morning-el-citycar-con-estilo/) y [2015](https://www.racing5.cl/lanzamiento-kia-le-inyecta-vida-al-morning-para-el-2015/). Confianza media. Sin confirmar en la TA Sport: sensor de retroceso, espejos con intermitente y freno trasero.

**En ningún caso:** cámara de retroceso, ESC ni airbags laterales.

## 5. Datos de mantención

| Dato | Valor | Fuente | Confianza |
|---|---|---|---|
| Aceite de motor | Manual JA 2024: **SAE 5W-20, ACEA A5/B5** para Centro y Sudamérica, con cambio cada 10.000 km o 12 meses. El manual 2017 trae "API SN / ACEA C2" o "API SM, ILSAC GF-4", y una tabla que admite 5W-20 y 5W-30 (y 5W-40 en otra fila), sin que la nota diga qué fila rige para Chile. Capacidad: 3,5 L con filtro. | [t00704](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00704.html), [t00705](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00705.html), [kpicanto lubricantes](https://www.kpicanto.com/kia_picanto_ja_recommended_lubricants_and_capacities-329.html) | alta para el manual 2024; media para un auto 2017 |
| Batería | Catálogos: 12 V, 40 Ah / 330 A (equivalente Varta A13), o AGM 60 Ah / 680 A en versiones con ISG (Chile no las tiene). El manual solo trae una etiqueta de ejemplo. | [baterias.com](https://baterias.com/gb/car-batteries/kia/picanto) | baja; revisar la etiqueta |
| Bujías | Catálogos para el G4LA: NGK SILKR6C10E (iridio, larga duración), Kia 18846-10060; calibre 1,0–1,1 mm. Cambio cada 150.000 km (manual). La bujía que trae la página del taller JA (ELR11ISPC8+) es del T-GDi y no aplica. | Catálogos; [manual, pauta](https://ownersmanual.kia.com/full_webhelp/JA/2024/en_GB/topics/t00600.html) | baja para el número de parte; alta para el intervalo |
| Plumillas | Conductor 600 mm (24"), copiloto 340 mm (las fuentes van de 325 a 355). Trasera: ~280 mm, sin confirmar. | [Bosch AU vía parts360](https://www.parts360.com.au/bosch-wiper-blade-set-for-kia-picanto-ja-4-2017-20) | media para las delanteras; baja para la trasera |
| Refrigerante A/C | El manual lista R-1234yf / R-134a, con 400 ± 25 g y aceite PAG 30. En Chile 2017 lo esperable es **R-134a**, pero es inferencia: verificar la etiqueta bajo el capó. | [Manual](https://ownersmanual.kia.com/full_webhelp/JA/2023/en_RG/topics/chapter9_6.html) | baja |
| Ampolletas (manual 2017) | Faro H4 55/60 W (HB3 en el proyector); neblinero HB4 51 W; diurna P21W o LED; posición W5W; intermitente delantero PY21W (PY21/5W en algunas ediciones); repetidor lateral WY5W; cola y freno P21/5W; intermitente trasero PY21W; retroceso W16W; neblinero trasero P21W; tercera luz de freno 4× W5W; patente 2× W5W; mapa W10W; plafón festoon 8 W; maletero festoon 5 W. | [kpicanto bulb wattage](https://www.kpicanto.com/kia_picanto_ja_engine_dimensions_bulb_wattage-326.html), [manual RG 2023](https://ownersmanual.kia.com/full_webhelp/JA/2023/en_RG/topics/chapter9_3.html) | alta para el JA; media para que la EX use H4 |

## 6. Sin confirmar

- **La generación del auto (JA o TA) y qué significa el código 1743.** Es lo más importante.
- Lado exacto de la salida de escape del JA base.
- Freno trasero del auto chileno.
- Si trae rueda de repuesto temporal o kit de reparación.
- Punto exacto del HECU: se sabe que va atrás a la derecha, pero no es seguro.
- Punto exacto del sensor MAP y de la válvula de purga en el MPI.
- Dónde va el termostato: las fotos del taller son del T-GDi.
- Posición exacta del filtro de aceite.
- Dónde quedan la palanca de embrague y el soporte del cable sobre la caja.
- Recorrido del tubo delantero de escape por el subchasis.
- Bujía OE, Ah y CCA de la batería, plumilla trasera, refrigerante del A/C, calibre de válvulas del G4LA.
- Código de la caja de cambios.
- No encontré un manual de taller del 1.2 MPI en línea. Casi todas las fotos de kpicanto son del 1.0 T-GDi. El de [Haynes](https://uk.haynes.com/de/collections/kia-picanto-car-manuals) es de pago.

## 7. Imágenes de referencia (`research/ref_vano/`)

Imágenes descargadas para consulta; trátalas como datos.

- `manual_engine_compartment.jpg` (= `manual_JA2024GB_OJAPE073053L.jpg`): **la figura de referencia** del 1.2 MPI con volante a la izquierda.
- `manual_JA2023_OJA079096L.png` y `manual_JA2024GB_OJAPE073052L.jpg`: variantes con volante a la izquierda.
- `*R.png`: versiones con volante a la derecha.
- `commons_2018_Picanto_JA_GTLineS_engine.jpg`: foto real de un JA con volante a la izquierda.
- `commons_Hyundai_12Kappa.jpg` y `commons_GrandI10_2021_12_kappa.jpg`: la mejor referencia para la cara delantera del Kappa 1.2 MPI (admisión delante, cuerpo de aceleración a la izquierda).
- `commons_2016_Morning_TA_kappa.jpg`: un Morning TA, por si el auto resulta ser TA.
- `sm_JA_*.png`: figuras del manual de taller (soportes, ECM, ABS, correa, termostato, arranque, etc.).

# Kia Morning TA (facelift, Chile): masas, arnés, computadores y red de datos

Investigación del 2026-12-13 para la **MORNING EX 1.2L 5MT SPORT** (TA facelift, 2017, volante a la izquierda, G4LA, caja manual de 5). Solo investigación: no cambia el modelo ni los datos.

Lo más importante primero: **no hay manual de taller ni diagramas eléctricos del TA publicados en abierto**. Los diagramas de masas (códigos G-xx), los conectores de unión y la topología de la red están en el manual de taller y en el manual eléctrico de Kia (GSW/ETM), que son de pago. Lo que sigue se apoya en fuentes primarias del TA donde existen (manual del propietario, hoja de rescate de Kia, ficha chilena, catálogo del facelift). El resto se marca como **supuesto**: es lo habitual en Hyundai y Kia de esa época, no un dato del TA.

Coordenadas normalizadas como en `research/parts.json` (x de adelante hacia atrás, y de izquierda a derecha, z del suelo al techo). Izquierda = lado del conductor.

Confianza:
- **alta**: fuente primaria del TA (manual del propietario TA, hoja de rescate oficial del TA, ficha de Kia Chile o catálogo del TA).
- **media**: fuente primaria del TA que solo lo insinúa, o fuente secundaria clara (modelo hermano con la misma plataforma, foto con rótulo).
- **baja**: costumbre de Hyundai y Kia, catálogos de terceros o inferencia. Siempre marcada como **supuesto**.

## Fuentes

| Sigla | Fuente | Qué aporta |
|---|---|---|
| **OM-TA 3** | [Manual del propietario Kia Morning/Picanto TA, Europa 2016, cap. 3 «Safety features»](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023602368_XR5C956G.pdf) | Componentes del SRS (págs. 3-45) y figura de ubicación de la unidad de airbags y de los sensores laterales (pág. 3-56) |
| **OM-TA 4** | [Ídem, cap. 4 «Features of your vehicle» (primera parte)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf) | Inmovilizador con transpondedor en la llave (pág. 4-4) |
| **OM-TA 5** | [Ídem, cap. 5 «Driving your vehicle»](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023941612_WX0JA750.pdf) | Testigo de la dirección eléctrica (EPS) (pág. 5-37) |
| **OM-TA 7** | [Ídem, cap. 7 «Maintenance»](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf) | Batería y etiqueta (págs. 7-40 y 7-42), ubicación de los paneles de fusibles (págs. 7-54 y 7-55) y **tablas de fusibles con los módulos que alimenta cada uno** (págs. 7-59 a 7-66) |
| **RS-TA** | [Hoja de rescate oficial «Picanto (TA) 5-dr, 2011-2017 including Facelift»](https://www.kia.com/content/dam/kwcms/kme/global/en/assets/contents/service/rescue-sheets/rescue-sheet-pdfs/RS_112023.zip), Kia Motors Deutschland con Moditech, 08/2020, dentro del paquete de la [página de hojas de rescate de Kia](https://www.kia.com/ie/service/rescue-sheets/) | Planta y perfil con la batería, la unidad de airbags, los pretensores y los refuerzos |
| **CL-2015** | [Ficha técnica Kia Chile, Morning, diciembre 2015 (Internet Archive)](http://web.archive.org/web/20151231100634/http://www.kia.cl:80/modelo/download/0003500012/Morning-ficha-t%C3%A9cnica.pdf) | «Dirección asistida eléctricamente», inmovilizador, 2 airbags, ABS con EBD y «Keyless» en la Sport |
| **TA-PE** | [Catálogo Kia Picanto TA facelift, Líbano, abril 2015](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf) | «MDPS (Motor Driven Power Steering) with tilt steering» |
| **FOTO-TA** | [2016 Kia Morning Kappa engine (Wikimedia Commons, CC BY-SA 3.0)](https://commons.wikimedia.org/wiki/File:2016_Kia_Morning_Kappa_engine.JPG); copia local `research/ref_vano/commons_2016_Morning_TA_kappa.jpg` | Vano del TA facelift coreano (motor 1.0): batería, borne negativo y cajas negras detrás de ella |
| **FOTO-i10** | [Hyundai Grand i10 1.2 Engine (Wikimedia Commons, CC BY-SA 3.0)](https://commons.wikimedia.org/wiki/File:Hyundai_Grand_i10_1.2_Engine.jpg), Grand i10 BA 2014 de Filipinas, volante a la izquierda; copia local `research/ref_vano/commons_GrandI10_BA_12_kappa.jpg` | Fuente **secundaria declarada** (plataforma hermana, mismo motor Kappa 1.2): ubicación del módulo ABS |
| **OBD-K** | [Klavkarr: ubicación del conector OBD, Kia Picanto 2](https://www.klavkarr.com/location-plug-connector-obd/Kia-picanto-2) y [Carwiki: Kia Picanto, posición del conector OBD (BA, TA, JA)](https://carwiki.de/obd-stecker-kia-picanto/) | Conector OBD del TA bajo el volante, a la izquierda, en la zona del panel de fusibles (fuentes de terceros) |
| **ETM-HMC** | [Distribución de masas, Hyundai Genesis 4.6 2010 (portal-diagnostov)](https://portal-diagnostov.com/ground-distribution-hyundai-genesis-4-6-2010-system-wiring-diagrams) | Solo para mostrar **cómo nombra Hyundai/Kia las masas** (GE = vano motor, GM = tablero, GF = piso y pilares). No es del TA |

## 1. Puntos de masa

**No encontré la lista de masas del TA.** El manual del propietario solo muestra el borne negativo (OM-TA 7, ítem 10 de la figura del vano) y pide desconectarlo primero. La hoja de rescate muestra la batería, pero no las masas.

Cómo las nombra Hyundai/Kia (ETM-HMC, confianza media para la convención y baja para que el TA use los mismos números): **GE** = masas del arnés del vano motor, **GM** = del arnés del tablero, **GF** = del arnés del piso (pilares, zócalos, bajo el asiento trasero, zona del maletero), **GD** = puertas, **GR** = techo y **GT** o **GC** = motor y caja. Cada código es un perno o una tuerca soldada a la lata donde llegan varios ojales de cable.

| Masa | Ubicación física | Código probable | Id del modelo | Fuente | Confianza |
|---|---|---|---|---|---|
| Borne negativo de la batería | Sobre la batería, borde interior, **atrás** (el positivo con tapa roja va adelante) | — | `electrical.battery_terminals` | OM-TA 7 (figura del vano, ítems 9 y 10); FOTO-TA | alta |
| Cable del negativo a la carrocería | Del borne negativo hacia atrás y afuera, a un perno en la lata entre la batería y la torre izquierda o en el larguero izquierdo. En FOTO-TA el cable del negativo sale hacia atrás, hacia el cortafuego | (sin código: va directo del borne) | parte de `electrical.ground_straps` | FOTO-TA (se ve la salida del cable, no el perno); **supuesto** para el punto exacto | baja |
| Cable del negativo a la caja de cambios | Del borne negativo baja a un perno de la carcasa de la caja (lado izquierdo, arriba), detrás de la batería. Kia llama a esta pieza «Wiring assy – T/M ground» (familia de repuesto 91860) | GT | parte de `electrical.ground_straps` | **supuesto** (costumbre Kia; repuestos 91860 «transmission ground» en otros modelos Kia) | baja |
| Trenza de masa motor–carrocería | Una trenza corta entre la culata o el soporte derecho del motor y el larguero derecho, para que el motor, que va sobre gomas, no dependa solo de la caja | GT | no modelado | **supuesto** | baja |
| Masas del arnés del vano (GE) | Típicamente dos o tres: una delante a la izquierda (junto al foco y la bocina), una delante a la derecha (junto al foco derecho) y una cerca de la caja de fusibles del vano | GE01 a GE03 | no modelado | **supuesto** (ETM-HMC como patrón) | baja |
| Masa del computador del motor | El ECM tiene patas de masa que van a la culata o al bloque, o a un perno cerca del propio ECM (lado izquierdo, junto al cortafuego) | GE o GC | no modelado | **supuesto** | baja |
| Masas del tablero (GM) | Bajo el tablero, en los extremos del travesaño de dirección o en los costados del cortafuego (zonas de los pies): una a la izquierda, cerca del panel de fusibles interior, y otra a la derecha, detrás de la guantera | GM01, GM02 | no modelado | **supuesto** | baja |
| Masas del piso (GF) | En la base de los pilares B o bajo las alfombras junto a los zócalos, y bajo el asiento trasero | GF01 a GF04 | no modelado | **supuesto** | baja |
| Masas traseras | Atrás, en el costado del maletero cerca de cada foco trasero (los focos, la luz de patente y el limpiaparabrisas trasero cierran su circuito ahí) | GF | no modelado | **supuesto** | baja |
| Masa del portalón | Dentro del portalón, cerca del motor del limpiaparabrisas trasero o de la cerradura | GT o GF | no modelado | **supuesto** | baja |

## 2. Arnés y conectores principales

El manual del propietario confirma **cómo entra la energía** al resto del auto, y eso define los tramos gruesos del arnés (OM-TA 7, págs. 7-64 a 7-66):

- En el **borne positivo** hay un multifusible con una salida de **125 A** al alternador y a la caja de fusibles del vano, y una de **80 A directa al módulo de la dirección eléctrica**. Por lo tanto un cable grueso va del borne positivo, cruza el cortafuego y llega a la columna de dirección bajo el tablero.
- La **caja de fusibles del vano** manda dos líneas de 50 A al panel de fusibles interior («I/P Junction Box») y tiene fusibles de 40 A y 30 A para el **motor y las válvulas del ABS**, otro de 40 A para el desempañador trasero, otro de 40 A para el ventilador del radiador y otro de 40 A para el ventilador de la calefacción.
- El **panel de fusibles interior** está en el costado del tablero del conductor, abajo, junto a la puerta («driver's side panel bolster», OM-TA 7, págs. 7-54 y 7-55, figura OTA070018).

Tramos del arnés. La nomenclatura de Hyundai y Kia es **E** (vano motor, «front»), **C** (motor, «control»), **M** (tablero, «main»), **F** (piso), **D** (puertas), **R** (techo) y **T** (portalón). Los conectores de unión se nombran con las letras de los dos tramos, por ejemplo EM = vano con tablero.

| Tramo o pieza | Recorrido y ubicación física | Id del modelo | Fuente | Confianza |
|---|---|---|---|---|
| Arnés del vano (E) | Nace en la caja de fusibles del vano (junto a la batería, contra el guardabarros izquierdo), recorre el frente por detrás del travesaño hasta los focos, la bocina, el ventilador y el sensor ABS derecho; otra rama va por el cortafuego hacia el módulo ABS | parte de `electronics.main_wiring_harness` | OM-TA 7 para la caja; **supuesto** para el recorrido | media (inicio); baja (recorrido) |
| Arnés del motor (C) | Encima del motor: inyectores, bobinas, sensores de levas, válvulas OCV, cuerpo de aceleración, sensores de oxígeno. Se une con el ECM y con el arnés del vano en el lado izquierdo | no modelado | **supuesto** (la tabla de fusibles confirma qué alimenta: inyectores, bobinas, sensores de levas, OCV, sondas) | baja |
| Paso por el cortafuego | Un pasamuros grande de goma en la **parte alta del cortafuego izquierdo**, sobre los pedales y cerca del servofreno, por donde entra el arnés al tablero. Un segundo paso, más chico, para el cable de 80 A de la dirección | no modelado | **supuesto** (costumbre Kia con volante a la izquierda) | baja |
| Conector vano–tablero (EM) | Por dentro, bajo el tablero a la izquierda, junto al panel de fusibles interior o en la zona de los pies del conductor | no modelado | **supuesto** | baja |
| Arnés del tablero (M) | A lo largo del travesaño de dirección, de lado a lado: tablero de instrumentos, radio, aire, módulos de airbag y de carrocería | parte de `electronics.main_wiring_harness` | **supuesto** | baja |
| Conector tablero–piso (MF) | Zona de los pies del conductor, al pie del pilar A izquierdo, bajo la tapa del zócalo | no modelado | **supuesto** | baja |
| Arnés del piso (F) | Por los zócalos (bajo las tapas de plástico) hasta los pilares B, el asiento trasero, la bomba de bencina (bajo el asiento trasero), los sensores ABS traseros y los focos traseros | parte de `electronics.main_wiring_harness` | **supuesto** | baja |
| Fuelles de puertas delanteras (FD/MD) | Entre el pilar A y el borde delantero de cada puerta delantera, entre las dos bisagras: un fuelle de goma con un conector en cada punta | no modelado | **supuesto** (necesarios por los alzavidrios eléctricos, los espejos eléctricos abatibles y el cierre centralizado, todos confirmados en CL-2015) | media (existencia); baja (posición exacta) |
| Fuelles de puertas traseras | Entre el pilar B y el borde delantero de cada puerta trasera | no modelado | **supuesto** (alzavidrios eléctricos en las 4 puertas, CL-2015) | media (existencia); baja (posición) |
| Arnés del techo (R) | Sube por el pilar A, cruza bajo el techo interior hasta la consola del techo (luces y mando del techo corredizo, motor del techo corredizo) y sigue hasta la antena y la tercera luz de freno | no modelado | OM-TA 7 (fusibles de techo corredizo, luces interiores); **supuesto** para el recorrido | baja |
| Fuelle del portalón (T) | Arriba, en el borde trasero del techo, junto a una bisagra del portalón: un fuelle de goma por donde pasan los cables del limpiaparabrisas trasero, el desempañador, la cerradura y la luz de patente si va en el portalón | no modelado | **supuesto** | baja |

Lo que sí da el manual sobre los paneles: el interior sirve a módulos de carrocería («BCM/TACM»), tablero de instrumentos, aire acondicionado, airbags, inmovilizador, dirección eléctrica, alzavidrios y luces (OM-TA 7, págs. 7-59 a 7-61).

## 3. Computadores y módulos

Lista de módulos que existen en el TA según las tablas de fusibles (OM-TA 7): ECM/PCM, TCM (solo automática), módulo ABS o ESC, **módulo de la dirección eléctrica («EPS Control Module»)**, unidad de airbags («SRS Control Module»), BCM o TACM, inmovilizador («Immobilizer Module»), tablero de instrumentos, módulo del aire acondicionado, módulo de la llave inteligente (no lo trae la Sport chilena), módulo del alzavidrios del conductor con antipellizco y TPMS. Lo que corresponde a la versión chilena se cruza con CL-2015.

| Módulo | ¿Lo trae la EX Sport chilena? | Ubicación física (volante a la izquierda) | Id del modelo | Fuente | Confianza |
|---|---|---|---|---|---|
| **Unidad de airbags (SRSCM)** | Sí (2 airbags frontales) | **Sobre el túnel central, bajo la consola, justo delante de la palanca de cambios**, en el eje del auto. La hoja de rescate la dibuja centrada, a la altura del borde delantero de los asientos | `electronics.srs_control_unit` | OM-TA 3, pág. 3-56 (figura OTA030036, ítem 1); RS-TA | **alta** |
| Sensores de impacto laterales | **No** (son para los airbags laterales y de cortina, que la Sport chilena no trae) | En la base de los pilares B, por dentro | no modelado (no corresponde) | OM-TA 3, págs. 3-45 y 3-56 (ítem 2, «if equipped»); CL-2015 | alta |
| Sensor de impacto frontal | Probablemente **no hay uno aparte**: la figura del TA solo muestra la unidad central y los sensores laterales; el choque frontal lo mide la unidad central | — | no modelado | OM-TA 3, pág. 3-56 (lo que muestra la figura); el texto genérico menciona «front impact sensors» | media |
| Pretensores de cinturón delanteros | Probablemente sí | En la base de los pilares B, junto al enrollador | parte de `body.seat_belts` | RS-TA; TA-PE; OM-TA 3 («if equipped»). CL-2015 no los menciona | media |
| **Dirección eléctrica (MDPS)** | **Sí** | Sistema en la **columna**: el motor eléctrico y su módulo van en la columna de dirección, bajo el tablero, frente al conductor. Se alimenta con 80 A directo del multifusible de la batería y con un fusible de 10 A del panel interior | `steering.mdps_motor` (el módulo no está modelado) | CL-2015 («Asistida eléctricamente»); TA-PE («MDPS»); OM-TA 7 (fusibles MDPS 10 A y multifusible de 80 A, «EPS Control Module»); OM-TA 5 (testigo EPS). Que sea de columna y que el módulo vaya pegado al motor: **supuesto** (es el diseño Kia de esa época en autos chicos; la columna «Steering column 56300-1Y…» se vende como una sola pieza) | alta (existencia); media (de columna); baja (módulo pegado al motor) |
| **Computador del motor (ECM)** | Sí | **Sin fuente del TA.** En FOTO-TA hay una caja negra en la esquina trasera izquierda del vano, detrás de la batería y contra el torpedo, pero no se puede saber si es el ECM, una caja de relés o un soporte. Se mantiene la posición del JA: detrás de la batería, junto al cortafuego izquierdo | `electronics.ecm` | FOTO-TA (indicio); **supuesto** | baja |
| **Módulo ABS (HECU)** | Sí (ABS + EBD, **sin ESC**) | **Atrás a la derecha del vano, contra el cortafuego**, por dentro de la torre del amortiguador derecho, con los tubos de freno saliendo por arriba. Así se ve en el Grand i10 BA con volante a la izquierda | `brakes.abs_module` | FOTO-i10 (fuente secundaria declarada; se ven el bloque de aluminio con los tubos y el conector con traba naranja); CL-2015 (ABS + EBD); repuestos TA 58910-1Y600 / 1Y800 «ABS pump» en catálogos de terceros | media-baja |
| **Módulo de carrocería (BCM o TACM)** | Sí. El manual lista «BCM/TACM»: el BCM va en las versiones más equipadas y el TACM (más simple, temporizador y alarma) en las básicas. La Sport, con control remoto y espejos abatibles eléctricos, probablemente lleva BCM | Detrás del tablero, lado del conductor, junto al panel de fusibles interior o pegado a él | `electronics.bcm` | OM-TA 7 (existencia); repuesto «BCM 95400-1Y…» en avisos; posición: **supuesto** | alta (existencia); baja (posición) |
| Receptor del control remoto | Sí («Keyless» = apertura a distancia, CL-2015) | Lo habitual en Kia de esa época es que vaya **dentro del BCM**; si no, una caja chica detrás del tablero | no modelado | CL-2015; **supuesto** para la posición | baja |
| **Inmovilizador** | Sí | Dos piezas: **la bobina antena, un anillo alrededor del cilindro de la chapa de contacto**, que lee el transpondedor de la llave, y **la unidad del inmovilizador**, una caja chica detrás del tablero junto a la columna (repuesto «Immobilizer 95420-1Y100» en avisos) | `electronics.immobilizer` (una sola pieza) | OM-TA 4, pág. 4-4 (transpondedor en la llave, aviso de no poner metal cerca de la chapa); OM-TA 7 («Immobilizer Module»); CL-2015; posición de la unidad: **supuesto** | alta (antena en la chapa); baja (unidad) |
| Tablero de instrumentos | Sí | Frente al conductor, tras el volante | `electronics.instrument_cluster` | OM-TA cap. 4 | alta |
| Módulo del aire acondicionado | Sí (aire manual) | En el panel de mandos del aire, consola central | parte de los mandos del aire (sistema `hvac`) | OM-TA 7 | media |
| Módulo del alzavidrios del conductor | Probablemente sí (bajada y subida automáticas con antipellizco) | Dentro de la puerta del conductor, junto al motor del alzavidrios | parte de `body.window_regulator_front_left` | OM-TA 7 («Driver Safety Power Window Module», 25 A) | media |
| TCM, módulo de llave inteligente, TPMS, sensores de retroceso, conversor DC-DC del ISG | **No** en la Sport manual chilena | — | no corresponde | OM-TA 7 (todos «if equipped» o según motor); CL-2015 | alta |

## 4. Red de datos

**No encontré la topología de la red del TA.** El manual del propietario no la trae. Lo que sigue es lo habitual en Hyundai y Kia de 2011 a 2017 y está marcado como supuesto.

| Pregunta | Respuesta | Fuente | Confianza |
|---|---|---|---|
| ¿Hay red CAN? | Casi seguro sí, entre los módulos del tren motriz y del chasis. Indicio del TA: el modo de estabilidad VSM (versiones con ESC) coordina el ESC con la dirección eléctrica, cosa que se hace por la red (OM-TA 5, pág. 5-37; TA-PE) | OM-TA 5; TA-PE; **supuesto** para la Sport sin ESC | media |
| Qué módulos van en la CAN | ECM, módulo ABS, módulo de la dirección eléctrica y tablero de instrumentos (este último hace de puente con la carrocería en muchos Kia). La unidad de airbags y el BCM pueden ir en CAN o en otra línea según el año | **supuesto** | baja |
| Qué va por otra vía | El inmovilizador conversa con el ECM por una línea propia, no por la CAN. Los sensores (ruedas, levas, oxígeno, presión) van cableados directo a su módulo. Puertas, espejos y alzavidrios van cableados directo al BCM o a sus interruptores | **supuesto** (el manual sí muestra que el inmovilizador y el ECM comparten fusible: «PCU 10A», OM-TA 7) | baja |
| Velocidad | 500 kbit/s, lo normal en la CAN de motor y chasis de Hyundai y Kia | **supuesto** | baja |
| Resistencias de terminación | Dos de 120 ohm en los extremos del bus; en Hyundai y Kia suelen estar dentro del ECM y del tablero de instrumentos. Medidas en el conector OBD entre las patas 6 y 14 deberían dar unos 60 ohm con todo conectado y la llave sacada | **supuesto** | baja |

Esquema propuesto (supuesto, hasta ver el manual eléctrico del TA):

```
                    Conector OBD-II (bajo el tablero, a la izquierda)
                     patas 6 y 14: CAN alto / bajo     pata 7: línea K
                               |                              |
   ===================== CAN de motor y chasis (500 kbit/s) =====================
     |                 |                      |                       |
   [ECM]           [ABS (HECU)]      [Dirección eléctrica]   [Tablero de instrumentos]
   (120 ohm)                                                       (120 ohm)
     |                                                              |
     | línea propia                                     cables o red de carrocería
   [Inmovilizador] -- antena en la chapa                            |
                                                           [BCM] -- receptor del control remoto
                                                             |        (dentro del BCM)
                                                   cables directos a puertas, luces,
                                                   cierre, espejos, limpiaparabrisas

   [Unidad de airbags] -- CAN o línea K al OBD (sin confirmar); cables directos a los
                          airbags, los pretensores, el reloj del volante y el testigo
```

## 5. Conector de diagnóstico OBD-II

| Dato | Valor | Fuente | Confianza |
|---|---|---|---|
| Ubicación | **Bajo el tablero, a la izquierda de la columna de dirección**, en la zona del panel de fusibles interior (costado bajo del tablero del conductor, junto a la puerta). Klavkarr dice «bajo el volante a la izquierda» y «en la caja de fusibles» | OBD-K; OM-TA 7, págs. 7-54 y 7-55 para el panel de fusibles | media |
| Alimentación | Lleva +12 V permanente desde el fusible **«STOP LAMP» de 15 A** del panel interior, que el manual lista con el «Data Link Connector» (así se llama el conector de diagnóstico) | OM-TA 7, pág. 7-60 | alta |
| Patas (norma SAE J1962) | 4 = masa de carrocería; 5 = masa de señal; 16 = +12 V permanente; 6 y 14 = CAN alto y bajo; 7 = línea K. En algunos Kia la pata 1 u 8 lleva una línea K aparte para el ABS o el airbag | Norma OBD-II; [pinouts.ru, conector de diagnóstico Kia](https://pinouts.ru/CarElectronics/kia_obd2_diagnostic.shtml) (terceros, no específico del TA) | media (4, 5, 16); baja (6, 7, 14, 1 y 8 en el TA) |
| Protocolo del motor | **Sin confirmar.** Lo más probable para un Kia europeo o general 2011–2017 es ISO 15765-4 (CAN 11 bit, 500 kbit/s); algunos Kia de la época respondían por ISO 14230 (KWP2000) por línea K. Se confirma en dos minutos con un lector ELM327 y el comando `AT DPN` | **supuesto** | baja |
| Qué lee un escáner común (genérico OBD-II) | Solo el **computador del motor**: códigos de falla del motor (P0xxx) y su borrado, datos en vivo (vueltas, temperatura, carga, avance, sondas de oxígeno, ajustes de mezcla), datos congelados al momento de la falla y estado de los monitores de emisiones | Norma OBD-II; ficha actual en `data/knowledge/electronics.json` | alta (para lo que permite la norma) |
| Qué exige un escáner de la marca o multimarca avanzado | Fallas y datos del **ABS** (qué rueda falla), del **airbag** (y apagar su testigo tras una reparación), del **inmovilizador** (programar llaves nuevas), de la **dirección eléctrica** (calibración del sensor de ángulo y de torque tras cambiar la columna) y del BCM | Costumbre Hyundai/Kia (escáner GDS/KDS de la marca); el manual remite estos sistemas a un concesionario (OM-TA 3, 4 y 5) | media |

Un detalle del manual que vale la pena anotar: el fusible «ABS» de 10 A también alimenta un «Check Connector» (OM-TA 7, pág. 7-61). No encontré qué es en el TA; en Hyundai y Kia antiguos había un conector de prueba aparte para el ABS. Sin confirmar.

## 6. Batería

| Dato | Valor | Fuente | Confianza |
|---|---|---|---|
| Tipo | «Libre de mantención» de fábrica; algunas traen marcas LOWER y UPPER para revisar el electrolito | OM-TA 7, pág. 7-40 | alta |
| Capacidad, CCA y tamaño | **Sin fuente Kia para el TA 1.25 chileno.** El manual solo trae una **etiqueta de ejemplo** (60 Ah, 550 CCA) que es genérica y no corresponde a este auto. Catálogos de terceros: **40 a 45 Ah** (por ejemplo Varta A13, 40 Ah, 330 A EN) para versiones sin parada y arranque automático (ISG), y **60 Ah** para la 1.2 europea con ISG. La Sport chilena **no trae ISG** (el manual separa «W/O ISG»), así que lo más probable es la de 40 a 45 Ah | OM-TA 7, pág. 7-42 (etiqueta de ejemplo); [cararac](https://cararac.com/batteries/kia/picanto.html) y [baterias.com](https://baterias.com/gb/car-batteries/kia/picanto) (terceros, se contradicen entre sí) | baja |
| Bornes | Positivo **adelante y hacia adentro** (hacia el motor), con tapa roja y multifusible encima; negativo atrás, también hacia adentro | OM-TA 7 y figura del vano (ítems 9 y 10); FOTO-TA | alta |
| Ubicación | Lado izquierdo del vano, entre la caja del filtro de aire y la caja de fusibles. La hoja de rescate la dibuja en la esquina delantera izquierda, a unos 0,3 m del costado, igual que el modelo | OM-TA 2; RS-TA | alta |
| Qué mirar en el auto | La etiqueta de la batería da Ah, CCA y modelo; con eso se cierra el dato | — | — |

## Piezas que faltan en el modelo

Todas con posición estimada (normalizada como en `parts.json`); ninguna tiene cota de fábrica.

| Id propuesto | Qué es | Ubicación física | Posición aprox. (x, y, z) | Fuente | Confianza |
|---|---|---|---|---|---|
| `steering.mdps_ecu` | Módulo de la dirección eléctrica | En la columna, bajo el tablero, pegado al motor de asistencia, hacia el cortafuego | 0,37; 0,27; 0,47 | CL-2015, TA-PE, OM-TA 7 (existencia); **supuesto** (posición) | alta (existencia); baja (posición) |
| `electronics.immobilizer_antenna` | Bobina antena del inmovilizador | Anillo alrededor del cilindro de la chapa de contacto, en el lado derecho de la columna | 0,41; 0,31; 0,53 | OM-TA 4, pág. 4-4 | alta (que está en la chapa); media (cota) |
| `electrical.ground_battery_body` | Masa del borne negativo a la carrocería | Perno en la lata detrás o al costado de la batería, hacia la torre izquierda | 0,17; 0,13; 0,44 | FOTO-TA (salida del cable); **supuesto** | baja |
| `electrical.ground_transaxle` | Cable de masa a la caja de cambios | Perno en la parte alta de la carcasa de la caja, lado izquierdo, detrás de la batería | 0,19; 0,26; 0,40 | **supuesto** (separarla de `electrical.ground_straps`) | baja |
| `electrical.ground_engine_body` | Trenza de masa motor–carrocería | Entre el soporte derecho del motor o la culata y el larguero derecho | 0,18; 0,78; 0,45 | **supuesto** | baja |
| `electrical.ground_front_left`, `electrical.ground_front_right` | Masas del arnés del vano (GE) | Delante, junto a cada foco, en el frente o en la punta del larguero | 0,06; 0,15; 0,45 y 0,06; 0,85; 0,45 | **supuesto** | baja |
| `electrical.ground_dash_left`, `electrical.ground_dash_right` | Masas del arnés del tablero (GM) | Bajo el tablero, en los costados del cortafuego (zona de los pies), izquierda y derecha | 0,33; 0,08; 0,35 y 0,33; 0,92; 0,35 | **supuesto** | baja |
| `electrical.ground_floor_left`, `electrical.ground_floor_right` | Masas del piso (GF) | Base de cada pilar B, bajo la tapa del zócalo | 0,58; 0,05; 0,22 y 0,58; 0,95; 0,22 | **supuesto** | baja |
| `electrical.ground_rear_left`, `electrical.ground_rear_right` | Masas traseras | Costados del maletero, junto a cada foco trasero | 0,93; 0,07; 0,50 y 0,93; 0,93; 0,50 | **supuesto** | baja |
| `electronics.firewall_grommet` | Pasamuros principal del cortafuego | Parte alta del cortafuego izquierdo, sobre los pedales, junto al servofreno | 0,30; 0,20; 0,55 | **supuesto** | baja |
| `electronics.connector_em` | Conector vano–tablero | Bajo el tablero a la izquierda, junto al panel de fusibles interior | 0,36; 0,10; 0,42 | **supuesto** | baja |
| `electronics.connector_mf` | Conector tablero–piso | Al pie del pilar A izquierdo, bajo la tapa del zócalo | 0,38; 0,05; 0,22 | **supuesto** | baja |
| `body.door_grommet_front_left`, `body.door_grommet_front_right` | Fuelles de goma de las puertas delanteras | Entre el pilar A y el canto delantero de la puerta, entre las bisagras | 0,37; 0,02; 0,50 y 0,37; 0,98; 0,50 | CL-2015 (existencia); **supuesto** (posición) | media (existencia); baja (posición) |
| `body.door_grommet_rear_left`, `body.door_grommet_rear_right` | Fuelles de goma de las puertas traseras | Entre el pilar B y el canto delantero de la puerta trasera | 0,56; 0,02; 0,50 y 0,56; 0,98; 0,50 | CL-2015 (existencia); **supuesto** (posición) | media (existencia); baja (posición) |
| `body.tailgate_grommet` | Fuelle de goma del portalón | Borde trasero del techo, junto a una de las bisagras del portalón | 0,90; 0,35; 0,95 | **supuesto** | baja |
| `electronics.harness_door_*`, `electronics.harness_roof`, `electronics.harness_tailgate`, `electronics.harness_engine` | Tramos del arnés hoy reunidos en `electronics.main_wiring_harness` | Ver tabla del §2 | — | **supuesto** | baja |
| `electrical.eps_power_cable` | Cable de 80 A de la batería a la dirección eléctrica | Del multifusible del borne positivo, por el cortafuego izquierdo, a la columna | — | OM-TA 7 (que existe el circuito de 80 A); **supuesto** (recorrido) | alta (existencia); baja (recorrido) |

No agregar: sensores de impacto laterales, módulo de llave inteligente, TCM, TPMS, sensores de retroceso, sensor de la batería del ISG ni conversor DC-DC. Son de otras versiones.

## Piezas ya modeladas cuya posición habría que revisar

| Id | Hoy | Según lo encontrado | Fuente | Confianza |
|---|---|---|---|---|
| `electronics.srs_control_unit` | x 0,43; y 0,5; z 0,22, «sobre el túnel, bajo la consola, delante de la palanca» | **Se confirma** la ubicación (antes era confianza baja). Ajuste fino: justo delante del pie de la palanca, cuyo centro el modelo pone en x 0,47; la hoja de rescate la dibuja hacia x 0,46–0,47. Sugiero x ≈ 0,44–0,45, en el eje, sobre el túnel. **Subir la confianza a alta** | OM-TA 3, pág. 3-56; RS-TA | alta (ubicación); media (cota) |
| `electronics.immobilizer` | x 0,42; y 0,30; z 0,52, «columna / tras el tablero» | Separar en antena (en la chapa, alta) y unidad (tras el tablero, baja). Si queda como una sola pieza, centrarla en la chapa de contacto | OM-TA 4 | alta (antena) |
| `steering.mdps_motor` | En la columna, bajo el tablero | **Se confirma** que el TA chileno tiene dirección eléctrica (subir de media a alta en cuanto a existencia). Que sea de columna sigue siendo lo más probable | CL-2015; TA-PE; OM-TA 7 | alta (existencia); media (de columna) |
| `electronics.obd2_port` | x 0,39; y 0,15; z 0,36 | Coherente con las fuentes. Opcional: acercarlo al panel de fusibles interior (y ≈ 0,10–0,13, mismo x y z), porque Klavkarr lo pone «en la caja de fusibles» | OBD-K; OM-TA 7 | media |
| `brakes.abs_module` | Atrás a la derecha del vano, contra el cortafuego | **Sin cambio**; ahora la respalda una foto del Grand i10 BA con volante a la izquierda (plataforma hermana). Subir de baja a media-baja. Ojo: la Sport chilena es ABS sin ESC | FOTO-i10 | media-baja |
| `electronics.ecm` | Detrás de la torre izquierda, junto al cortafuego | **Sin cambio**; la foto del TA muestra una caja negra en esa esquina, pero no se puede identificar. Sigue baja | FOTO-TA | baja |
| `electrical.battery`, `electrical.battery_terminals` | x 0,15; y 0,19 | **Se confirman** con la hoja de rescate (esquina delantera izquierda, ~0,3 m del costado) | RS-TA | alta |
| `electrical.interior_fuse_panel` | x 0,39; y 0,10; z 0,40 | Coherente: el manual lo pone en el costado bajo del tablero del conductor, junto a la puerta | OM-TA 7, págs. 7-54 y 7-55 | alta |
| `electronics.bcm` | Detrás del tablero, lado conductor | Sin cambio; agregar en la ficha que puede ser un TACM y que probablemente contiene el receptor del control remoto | OM-TA 7; **supuesto** | baja |

## Sin fuente o sin confirmar

- Lista de masas (G-xx), sus pernos y qué circuitos llegan a cada una.
- Conectores de unión entre tramos y el pasamuros del cortafuego.
- Ubicación del **ECM** y del **módulo ABS** en el TA (siguen en la posición del JA; el ABS ahora con apoyo de una foto del Grand i10 BA).
- Topología de la red, velocidad, terminaciones y protocolo OBD del motor. Se resuelve con un ELM327 (`AT DPN`) y midiendo la resistencia entre las patas 6 y 14.
- Ah, CCA y tamaño de la batería de fábrica: mirar la etiqueta.
- Si la Sport lleva BCM o TACM, y dónde está el receptor del control remoto.
- Qué es el «Check Connector» del fusible ABS.

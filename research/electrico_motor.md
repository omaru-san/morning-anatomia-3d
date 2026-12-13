# Circuitos eléctricos del motor: recorridos de la corriente y de las señales

Investigación del 2026-12-13 para el Kia Morning TA facelift 2017, versión chilena «EX 1.2L 5MT SPORT», motor Kappa 1.25 MPI (G4LA), caja manual de 5, acelerador electrónico, llave con inmovilizador (sin llave inteligente) y A/C manual. Complementa [ta.md](ta.md).

## Cómo leer este documento

Confianza, con el mismo criterio de `ta.md`:

- **alta**: fuente primaria del TA (manual del propietario TA).
- **media**: fuente del mismo motor G4LA en otro auto, o catálogo de repuestos coincidente entre varias fuentes.
- **baja**: inferencia a partir de lo habitual en Hyundai/Kia de la época, o un solo catálogo de terceros.

Lo marcado **(supuesto)** es una inferencia, no un dato. Ninguna fuente abierta trae el diagrama eléctrico del TA: no encontré el manual de taller del TA ni el del i10/i20 con el G4LA publicados de forma abierta (solo fragmentos sin texto legible en Scribd). Por eso los recorridos se arman con lo que dice el manual del propietario sobre **qué protege cada fusible**, más lo habitual en Hyundai/Kia de esos años. Los nombres de los fusibles del vano motor están dibujados como símbolos en el manual; los que se leen como texto se citan tal cual (ALT, IG1, IG2, AMS, IGN COIL, INJECTOR, FUEL PUMP).

### Fuentes

| Sigla | Fuente | Qué aporta |
|---|---|---|
| **OM-TA-7** | [Manual del propietario Kia Morning TA, Europa MY16, cap. 7 «Maintenance» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf), págs. 7-53 a 7-67 | Tablas de fusibles del tablero, del vano motor y de la tapa del borne de la batería, con lo que protege cada uno; aviso de que el ventilador puede partir con el motor apagado (pág. 7-26, sección refrigerante) |
| **OM-TA-5** | [Manual del propietario TA, cap. 5 «Driving your vehicle» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023941612_WX0JA750.pdf), págs. 5-4 a 5-7 | Posiciones de la llave (LOCK, ACC, ON, START) y procedimiento de partida |
| **OM-TA-4** | [Manual del propietario TA, cap. 4 «Features of your vehicle» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf), págs. 4-3/4-4, 4-63 a 4-66, 4-95/4-96 | Inmovilizador con transpondedor en la llave; testigos de carga, aceite, motor (MIL), temperatura (120 ± 3 °C) e inmovilizador; uso del A/C |
| **JA-EE** | [kpicanto.com: Kia Picanto (JA), Engine Electrical System](https://www.kpicanto.com/kia_picanto_ja_engine_electrical_system-418.html) | Manual de taller del **JA** (no TA): alternador con regulador interno, datos del motor de partida. Fuente secundaria, otra generación |
| **JA-EC** | [kpicanto.com: Kia Picanto (JA), Engine Control / Fuel System](https://www.kpicanto.com/kia_picanto_ja_engine_control_fuel_system-443.html) | Tipos de sensor del **JA**; la página mezcla el motor turbo T-GDI con el MPI, así que solo sirve como referencia general |
| **MAPCO** | [MAPCO 13598, alternador 90 A, Kia Picanto II (TA) 1.2 G4LA con start-stop](https://www.mapco.com/en/carparts/41832/mapco-13598-alternator/) | Alternador de 90 A para el TA 1.2 **con ISG**, OE 37300-03600/03605 |
| **WD-70** | [Wagendass, alternador 70 A, reemplazo de Kia 37300-03500/03550](https://wagendass.com/en/automotive-alternators/14041-alternator-replacing-VALEO-2609013-kia-37300-03500.html) | Alternador de 70 A para Picanto e i10 1.2 G4LA desde 2011, borne B+ M8 |
| **GER-ST** | [Gerrits Automotive, motor de partida Kia Picanto TA 1.2 G4LA (3610003400)](https://www.gerritsautomotive.nl/en/part/kia/picanto/starter/18170734) | Motor de partida 12 V, 0,9 kW, de un TA 1.2 manual 2012 desarmado |

---

## 1. Carga (alternador)

### a) Recorrido

1. **Motor en marcha.** La correa de accesorios hace girar el alternador (cara delantera del motor, arriba a la derecha).
2. **Excitación con contacto.** Con la llave en ON, el fusible **IGN1 10 A** del tablero alimenta un terminal del alternador; el manual lo nombra expresamente: «Alternator (G3LA/G4LA)» en IGN1 (OM-TA-7, pág. 7-61). Esa corriente pequeña «despierta» al regulador interno. **(supuesto)** Por ese mismo circuito se enciende el **testigo de batería** del tablero: con contacto y motor detenido el testigo está encendido; cuando el alternador ya produce, se apaga (OM-TA-4, pág. 4-64, describe el testigo como aviso de falla del generador o del sistema de carga).
3. **Regulación.** El alternador lleva un regulador electrónico interno que mantiene el voltaje (habitual en Hyundai/Kia; en el JA está documentado como «IC regulator built-in type», JA-EE). El TA además tiene **AMS** (Alternator Management System): un fusible **AMS 10 A** va montado en la tapa del borne positivo de la batería y otro fusible **AMS 10 A** en el vano alimenta al computador del motor (OM-TA-7, págs. 7-64, 7-66 y 7-67). Con AMS, el computador del motor puede pedir más o menos carga según el consumo y la aceleración (por ejemplo, cargar menos al acelerar a fondo). **(supuesto)** En el TA esto se hace con un cable de mando entre el computador y el alternador (terminal «C») y un cable de retorno de carga (terminal «FR»), como en otros Hyundai/Kia sin comunicación LIN; en el JA ya es por LIN (JA-EE).
4. **Salida de potencia.** La corriente de carga sale por el **borne B+** del alternador (perno con tuerca, M8 según WD-70) por un cable grueso hasta el **multifusible ALT de 125 A** del vano motor, que protege «Alternator, PCB Fuse & Relay Box» (OM-TA-7, pág. 7-65). Desde ahí entra a la barra común de la caja de fusibles y al borne positivo de la batería, y reparte a todos los consumidores.
5. **Retorno por masa.** El cuerpo del alternador está atornillado al motor; la corriente vuelve por el block, el cable de masa motor–carrocería y el cable del borne negativo de la batería **(supuesto en el detalle; el principio es universal)**.

Amperaje nominal: **70 A** en los TA 1.2 sin start-stop (OE 37300-03500/03550, WD-70) y **90 A** en los que traen ISG (OE 37300-03600/03605, MAPCO). La versión chilena no trae ISG (la ficha chilena no lo menciona; `ta.md` §3), así que lo más probable es **70 A** (confianza media-baja: mirar la etiqueta del alternador). El JA sin ISG trae 90 A (JA-EE), pero es otro auto.

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Alternador (con regulador interno) | `electrical.alternator` |
| Batería | `electrical.battery` |
| Bornes de la batería y fusible AMS en la tapa del positivo | `electrical.battery_terminals` |
| Multifusible ALT 125 A y fusible AMS 10 A del vano | `electrical.engine_fuse_box` |
| Fusible IGN1 10 A (tablero) | `electrical.interior_fuse_panel` |
| Testigo de batería | `electronics.instrument_cluster` |
| Computador del motor (AMS) | `electronics.ecm` |
| Correa de accesorios | `engine.drive_belt` |
| Cables de masa | `electrical.ground_straps` |
| Cable grueso B+ del alternador a la caja de fusibles | no modelado (forma parte del arnés, `electronics.main_wiring_harness`) |

### c) Fuentes y confianza

- Fusibles ALT 125 A, IGN1 → alternador y AMS: OM-TA-7 → **alta**.
- Testigo de batería: OM-TA-4 → **alta** (qué indica); **baja** (cómo está cableado).
- Regulador interno: JA-EE y catálogos (WD-70, MAPCO) → **media**.
- 70 A sin ISG / 90 A con ISG: WD-70 y MAPCO → **media-baja**.

### d) Sin confirmar

- Si el TA chileno trae el AMS conectado o solo el fusible (el manual es la edición europea).
- Terminales exactos del conector del alternador del TA (L, C, FR o solo uno).
- Voltaje de regulación del TA (en el JA: 14,5 ± 0,3 V, JA-EE).

---

## 2. Arranque (motor de partida)

### a) Recorrido

1. **Alimentación de la chapa de contacto.** Desde la batería, dos fusibles de 40 A del vano llegan a la chapa de contacto (el interruptor que mueve la llave): el **IG1 40 A** (alimenta la chapa y la caja del vano) y el **IG2 40 A** (alimenta la chapa y el **relé de partida**) (OM-TA-7, pág. 7-65). La chapa está siempre con corriente aunque la llave esté en LOCK.
2. **Llave en ON: chequeo del inmovilizador.** Al girar a ON, la antena que rodea el cilindro de la chapa lee el transpondedor (un chip sin pila) de la llave. El módulo del inmovilizador compara el código y se lo confirma al computador del motor; si la llave no es válida, el motor no parte (OM-TA-4, pág. 4-3/4-4). El testigo del inmovilizador se enciende en ON y se apaga al arrancar; si parpadea, hay falla (OM-TA-4, pág. 4-65). El módulo y el computador se alimentan con contacto por el fusible **PCU 10 A** del tablero, que protege «Immobilizer Module, ECM/PCM» (OM-TA-7, pág. 7-61). En el TA es un **módulo aparte** (no integrado al computador): existe como repuesto («Wegfahrsperre Steuergerät 95420-1Y100», Picanto MK2 2011-2017, visto en un aviso de eBay en el resumen del buscador; confianza baja). Hyundai/Kia llama «SMARTRA» a este sistema en varios modelos de la época **(supuesto para el TA; no hay fuente que use ese nombre para el Morning)**.
3. **Llave en START.** La chapa entrega corriente al fusible **START 10 A** del tablero, que protege «Ignition Lock Switch, ECM/PCM, PCB fuse & Relay Box (Start Relay)» (OM-TA-7, pág. 7-59). Esa señal hace dos cosas: le avisa al computador del motor que se está dando partida y energiza la **bobina del relé de partida**.
4. **Quién cierra el relé.** El relé de partida también figura en el fusible de 10 A del vano que alimenta al computador y sus actuadores (junto con los relés del A/C y del ventilador; OM-TA-7, págs. 7-66 y 7-67). **(supuesto)** Lo más probable es que el computador del motor controle la masa de la bobina del relé de partida y solo la cierre si el inmovilizador aprobó la llave. Así el inmovilizador corta también el motor de partida, no solo la inyección.
5. **Pedal de embrague.** El manual pide pisar el embrague a fondo y poner neutro para dar partida (OM-TA-5, pág. 5-6). **No encontré fuente que confirme que el TA tenga un interruptor que impida la partida sin embrague.** El modelo ya tiene `electronics.clutch_switch` («habilita la partida»), con confianza media y fuente del JA. Se puede comprobar en el auto: en neutro y con freno de mano, girar a START sin pisar el embrague; si no gira, el interruptor existe.
6. **Solenoide y motor de partida.** El contacto del relé de partida (alimentado por el IG2 40 A) manda corriente al terminal pequeño «S» del **solenoide** montado sobre el motor de partida. El solenoide hace dos cosas: empuja el piñón para que engrane con la corona del volante y cierra un contacto grueso que une el cable directo de la batería con el motor eléctrico. Ese cable grueso va del borne positivo de la batería al motor de partida **sin fusible** (lo habitual; **supuesto** para el TA, el manual no lo nombra).
7. **Masa.** El motor de partida está apernado a la campana de la caja; la corriente (cientos de amperes) vuelve por el block y el cable de masa al negativo de la batería.
8. **Al soltar la llave** vuelve a ON, se corta el START, el relé se abre y el piñón se retira. El manual pide no dar partida más de 10 segundos seguidos y esperar 5 a 10 segundos entre intentos (OM-TA-5, pág. 5-6).

Motor de partida: **12 V, 0,9 kW** (GER-ST, un repuesto usado de un TA 1.2 manual; confianza media-baja). OE 36100-03400 / 03100 / 03150 según catálogos.

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Batería y bornes | `electrical.battery`, `electrical.battery_terminals` |
| Fusibles IG1 40 A, IG2 40 A (vano) | `electrical.engine_fuse_box` |
| Fusibles START 10 A y PCU 10 A (tablero) | `electrical.interior_fuse_panel` |
| Chapa de contacto (llave) | no modelado |
| Antena del inmovilizador (anillo en la chapa) y módulo | `electronics.immobilizer` (las dos cosas en una pieza) |
| Llave con transpondedor | no modelado |
| Relé de partida | no modelado (dentro de `electrical.engine_fuse_box`) |
| Interruptor del pedal de embrague | `electronics.clutch_switch` (función de partida sin confirmar) |
| Computador del motor | `electronics.ecm` |
| Motor de partida con solenoide | `electrical.starter_motor` |
| Cable grueso batería → motor de partida | no modelado |
| Cables de masa | `electrical.ground_straps` |
| Testigo del inmovilizador | `electronics.instrument_cluster` |

### c) Fuentes y confianza

- Fusibles y qué alimentan: OM-TA-7 → **alta**.
- Posiciones de la llave, procedimiento y límites de tiempo: OM-TA-5 → **alta**.
- Inmovilizador con transpondedor, módulo y testigo: OM-TA-4 y OM-TA-7 → **alta** (que existe y cómo actúa para el usuario).
- Control del relé por el computador del motor → **baja** (supuesto).
- Potencia del motor de partida → **media-baja**.

### d) Sin confirmar

- Si existe el interruptor de embrague que bloquea la partida.
- Si el relé de partida lo comanda el computador del motor o el módulo del inmovilizador, y por qué lado (alimentación o masa).
- Nombre comercial del sistema del inmovilizador (SMARTRA u otro).

---

## 3. Alimentación del computador del motor

### a) Recorrido

1. **Alimentación permanente (memoria).** Un fusible de **10 A** del vano protege «ECM/TCM/PCM, PCB Fuse & Relay Box (Engine Control Relay)» (OM-TA-7, págs. 7-66 y 7-67). **(supuesto)** Es la línea siempre viva: mantiene la memoria del computador (códigos de falla, aprendizajes del ralentí y del acelerador) y alimenta la bobina del relé principal. Además el fusible **AMS 10 A** también va al computador (OM-TA-7, págs. 7-66/7-67), probablemente para medir el voltaje real de la batería **(supuesto)**.
2. **Señal de contacto.** Con la llave en ON, el fusible **PCU 10 A** del tablero alimenta al computador (y al inmovilizador) (OM-TA-7, pág. 7-61). Es la señal con la que el computador «se despierta».
3. **Relé principal («Engine Control Relay»).** Al despertar, el computador cierra el relé principal conectando a masa su bobina **(supuesto: así funciona en Hyundai/Kia)**. El relé recibe corriente por un fusible de **30 A** del vano que protege «PCB Fuse & Relay Box (Engine Control Relay, Fuse: F23 10A)» (OM-TA-7, pág. 7-65).
4. **Lo que alimenta el relé principal.** Su salida reparte a los fusibles del motor (OM-TA-7, págs. 7-66 y 7-67):
   - **IGN COIL 20 A**: bobinas de encendido y condensador.
   - **INJECTOR 15 A**: los 4 inyectores (y, en la versión con faros de proyector, también las bobinas de los relés principal y de bomba).
   - Un **10 A** de sensores y actuadores: sensores de posición de los árboles de levas #1 y #2, sondas de oxígeno anterior y posterior, válvula de purga del canister, válvulas de control de aceite (OCV) #1 y #2, y las bobinas de los relés del A/C, del ventilador y de partida.
   - El propio computador (entrada de potencia).
5. **Masas.** El computador tiene varios pines de masa que van a un punto de masa del arnés del motor **(supuesto: ubicación sin fuente)**. Los sensores no van a la carrocería: usan una masa «limpia» que les da el propio computador junto con una alimentación de referencia de 5 V **(supuesto, estándar)**.
6. **Al apagar.** Con la llave en LOCK se corta el PCU; el computador puede mantener el relé principal unos segundos para guardar datos y, si hace falta, dejar el ventilador funcionando **(supuesto; coincide con el aviso de OM-TA-7 de que el ventilador puede funcionar con el motor detenido)**.

Otras entradas que el computador recibe con contacto, según la tabla del tablero (OM-TA-7, págs. 7-59 a 7-61): **BLOWER 10 A** (sabe si el ventilador del habitáculo está encendido), **HTD MIRR 10 A** (sabe si está encendido el desempañador; **supuesto**: para subir el ralentí y la carga del alternador) y **START 10 A** (señal de partida).

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Computador del motor | `electronics.ecm` |
| Relé principal (Engine Control Relay) | no modelado (dentro de `electrical.engine_fuse_box`) |
| Fusibles 30 A, 10 A, AMS, IGN COIL, INJECTOR (vano) | `electrical.engine_fuse_box` |
| Fusibles PCU, BLOWER, HTD MIRR, START (tablero) | `electrical.interior_fuse_panel` |
| Arnés del motor y masas | `electronics.main_wiring_harness`, `electrical.ground_straps` |
| Conector de diagnóstico | `electronics.obd2_port` |

### c) Fuentes y confianza

- Qué fusible alimenta qué: OM-TA-7 → **alta**.
- Lógica del relé principal y masas → **baja** (lo habitual en Hyundai/Kia; sin diagrama del TA).

### d) Sin confirmar

- Cuál de los fusibles de 10 A rotulados con el símbolo del motor es la línea permanente y cuál la de después del relé (los rótulos son dibujos «E1/E2/E3/S1», no texto).
- Puntos de masa del computador.
- Fabricante del computador (catálogos citan un número 39111-03686 para el TA 1.2 manual, sin confirmar).

---

## 4. Bomba de bencina

### a) Recorrido

1. El fusible **FUEL PUMP 15 A** del vano protege el «Fuel Pump #1 Relay» (OM-TA-7, págs. 7-66 y 7-67). El «Fuel Pump #2 Relay» es solo para motores flex o el LPG (B3LA): no aplica al G4LA.
2. La bobina del relé de bomba se alimenta después del relé principal (en la versión con faros de proyector, el fusible INJECTOR 15 A figura alimentando «Fuel Pump #1 Relay», OM-TA-7, pág. 7-67). **(supuesto)** El computador del motor la cierra a masa.
3. **Al dar contacto (ON)** el computador hace funcionar la bomba unos segundos para presurizar la tubería («cebado»). **No encontré la duración para el TA.** Lo habitual en Hyundai/Kia es entre 1 y 3 segundos **(supuesto)**; se oye como un zumbido bajo el asiento trasero.
4. **Durante la partida y con el motor en marcha** la bomba funciona mientras el computador recibe pulsos del sensor del cigüeñal. Si el motor se detiene (sin pulsos), el computador corta la bomba en pocos segundos **(supuesto, estándar)**.
5. La corriente sale del relé por el arnés hacia atrás, al módulo de la bomba dentro del estanque (acceso bajo el cojín del asiento trasero), y vuelve por una masa a la carrocería cerca del estanque **(supuesto)**.
6. **Corte por choque:** la tabla de fusibles del TA no muestra interruptor de inercia ni relé de corte. **(supuesto)** El corte en un choque es el mismo del punto 4: si el motor se detiene, el computador apaga la bomba. No hay fuente que diga si la unidad de airbags manda una señal de corte al computador en el TA.

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Fusible FUEL PUMP 15 A | `electrical.engine_fuse_box` |
| Relé de bomba #1 | no modelado (dentro de `electrical.engine_fuse_box`) |
| Computador del motor | `electronics.ecm` |
| Módulo de bomba (bomba, filtro, aforador) | `fuel.pump_module`, `fuel.filter` |
| Cableado al estanque | `electronics.main_wiring_harness` |
| Unidad de airbags (posible señal de choque) | `electronics.srs_control_unit` |

### c) Fuentes y confianza

- Fusible y relé #1: OM-TA-7 → **alta**.
- Comando por el computador, cebado y corte → **baja** (supuesto habitual).

### d) Sin confirmar

- Segundos de cebado.
- Si hay corte por señal del airbag.
- Punto de masa de la bomba.

---

## 5. Encendido e inyección

### a) Recorrido

**Encendido**

1. Con el relé principal cerrado, el fusible **IGN COIL 20 A** alimenta las **bobinas de encendido y el condensador** (OM-TA-7, págs. 7-66 y 7-67).
2. El TA 1.25 usa **una bobina tipo lápiz por cilindro** (4 en total), metida en el pozo de cada bujía sobre la tapa de válvulas, con conector de 2 pines: alimentación de 12 V y señal de disparo desde el computador. Catálogos citan el OE 27301-03110 para el G4LA del TA y lo describen como «pencil coil 1×1» (resumen del buscador de [Bosch en buycarparts](https://www.buycarparts.co.uk/bosch/7886570) y de [Facet en winparts](https://winparts.co.uk/engine-parts-accessories/ignition/ignition-coil/c612/ignition-coil-made-in-italy-oe-equivalent-9-6512-facet/p1395077.html); las páginas no se pudieron abrir). El conector de 2 pines está confirmado en una bobina del TA 1.0 ([Gerrits, bobina Picanto TA G3LA](https://www.gerritsautomotive.nl/en/part/kia/picanto/ignition+coil/10452927)). Confianza **media**.
3. El **condensador** está conectado entre la alimentación de las bobinas y masa. No es parte del encendido en sí: filtra las interferencias eléctricas que producen las bobinas para que no se oigan en la radio ni molesten a otros módulos **(función: supuesto habitual; su existencia y su fusible: OM-TA-7)**.
4. El computador calcula el momento de la chispa con el sensor del cigüeñal (posición y vueltas), los de levas (qué cilindro está en compresión), el MAP (carga) y el de detonación (para atrasar si golpea). Para disparar, corta la corriente de la bobina del cilindro que toca; el campo magnético colapsa, el secundario genera miles de volts y salta la chispa en la bujía. La masa de la chispa es la culata **(principio general)**.

**Inyección**

5. El fusible **INJECTOR 15 A** alimenta los inyectores #1 a #4 (el #4 «G4LA» expresamente; OM-TA-7, pág. 7-66).
6. Cada inyector tiene 12 V permanentes mientras el relé principal esté cerrado; el computador abre cada uno conectando su otro cable a masa durante unos milisegundos, en orden de encendido (secuencial) **(supuesto habitual en MPI)**. Están en el riel sobre los conductos de admisión.
7. La cantidad de bencina sale del MAP/IAT, la temperatura del refrigerante, el acelerador y la corrección de la sonda de oxígeno anterior.

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Fusibles IGN COIL 20 A e INJECTOR 15 A | `electrical.engine_fuse_box` |
| Relé principal | no modelado |
| Bobinas de encendido (4, tipo lápiz) | `ignition.coils` |
| Bujías | `ignition.spark_plugs` |
| Condensador | `ignition.condenser` |
| Riel e inyectores | `fuel.rail_injectors` |
| Computador del motor | `electronics.ecm` |

### c) Fuentes y confianza

- Fusibles, existencia del condensador y del inyector #4 «G4LA»: OM-TA-7 → **alta**.
- Bobina tipo lápiz por cilindro → **media** (catálogos).
- Lógica de disparo e inyección secuencial → **media-baja** (estándar de la época).

### d) Sin confirmar

- Dónde va físicamente el condensador (en el modelo está «junto a las bobinas en la culata», sin fuente).
- Si la bobina tiene el transistor de potencia adentro o lo tiene el computador (los 2 pines sugieren que lo tiene el computador).

---

## 6. Sensores y actuadores del motor

Tipos de señal: **analógica 0–5 V** (un voltaje que sube y baja), **resistencia variable** (termistor: el computador mide cómo cambia), **pulsos** (onda cuadrada o alterna), **piezoeléctrica** (genera su propio voltaje al vibrar), **comando PWM** (el computador prende y apaga muy rápido para dosificar).

| Componente | Qué mide o hace | Señal o mando | Alimentación (OM-TA-7 cuando se indica) | Id del modelo | Confianza |
|---|---|---|---|---|---|
| Sensor del cigüeñal (CKP) | Posición y velocidad del motor; sin él no hay chispa ni inyección | Pulsos al leer una rueda dentada. En el JA sin ISG está documentado como sensor magnético de bobina (genera voltaje alterno solo, 2 cables); los de ISG son de efecto Hall (JA-EC) | Magnético: no necesita alimentación | `electronics.sensor_ckp` | baja para el tipo en el TA |
| Sensores de levas (CMP) #1 admisión y #2 escape | Identifican el cilindro y miden cuánto movió cada árbol el CVVT | Pulsos de efecto Hall (3 cables: 12 V, masa, señal) | Fusible 10 A de sensores: «Camshaft Position Sensor #1/#2» | `electronics.sensor_cmp_intake`, `electronics.sensor_cmp_exhaust` | alta (existencia y fusible); media (Hall) |
| MAP/IAT (presión y temperatura de admisión) | Vacío en el múltiple (carga del motor) y temperatura del aire | MAP: analógica 0–5 V; IAT: termistor | Referencia de 5 V del computador **(supuesto)** | `electronics.sensor_map_iat` | media |
| Cuerpo de aceleración electrónico (motor + TPS) | El computador abre la mariposa con un motorcito; dos sensores informan la posición | Mando: PWM al motor en ambos sentidos. TPS: dos señales 0–5 V que se cruzan (una sube y otra baja) para detectar fallas | Desde el computador | `electronics.sensor_tps` (sensor), `intake.throttle_body` (cuerpo) | media |
| Pedal del acelerador (APS) | Cuánto pisa el conductor | Dos señales 0–5 V independientes (la segunda a la mitad de la primera en el JA, JA-EC) | 5 V del computador | `intake.accelerator_pedal` (el sensor va dentro del pedal) | media |
| Temperatura del refrigerante (ECT) | Temperatura del motor: mezcla en frío, ralentí, ventilador, aguja del tablero | Termistor (resistencia baja al calentarse) | Desde el computador | `electronics.sensor_ect` | media |
| Sensor de detonación | Escucha golpes («cascabeleo») en el block | Piezoeléctrica (2 cables, genera su señal) | Ninguna | `electronics.sensor_knock` | media |
| Sonda de oxígeno anterior (antes del catalizador) | Si la mezcla está rica o pobre, para corregir la inyección | Voltaje 0,1–0,9 V (sonda de circonio de salto) **(supuesto para el TA)** + calefactor | Calefactor: fusible 10 A de sensores, «Oxygen Sensor (UP)»; el computador comanda la masa del calefactor por PWM **(supuesto)** | `electronics.sensor_o2_upstream` | alta (existencia); media (tipo) |
| Sonda de oxígeno posterior (después del catalizador) | Vigila que el catalizador funcione | Igual que la anterior | Fusible 10 A de sensores, «Oxygen Sensor (DOWN)» | `electronics.sensor_o2_downstream` | alta (existencia) |
| Válvulas de control de aceite CVVT (OCV) #1 y #2 | Mandan aceite a los variadores para adelantar o atrasar cada árbol de levas | Solenoide con PWM; 12 V del fusible, el computador maneja la masa | Fusible 10 A de sensores, «Oil Control Valve #1/#2» | `engine.cvvt_oil_control_valves` | alta (existencia y fusible) |
| Válvula de purga del canister | Deja pasar los vapores de bencina del canister al motor para quemarlos | Solenoide con PWM | Fusible 10 A de sensores, «Canister Purge Solenoid Valve» | `fuel.purge_control_valve` | alta (existencia y fusible) |
| Interruptor de presión de aceite | Enciende el testigo de aceite si la presión es baja | Contacto a masa: cerrado sin presión (testigo encendido con contacto y motor detenido), abierto con presión. Va directo al tablero **(supuesto en el cableado)** | Desde el tablero | `lubrication.oil_pressure_switch` | alta (comportamiento del testigo, OM-TA-4); baja (cableado) |
| Sensor de velocidad del vehículo | Velocidad, para el ralentí y el computador a bordo | Pulsos | Fusible TCU 10 A del tablero: «Vehicle Speed Sensor» (pág. 7-60) | `electronics.sensor_vehicle_speed` | alta (fusible) |
| Testigo de falla del motor (MIL) | Avisa fallas de emisiones | Lo enciende el computador | — | `electronics.instrument_cluster` | alta (OM-TA-4) |

El testigo de temperatura se enciende sobre **120 ± 3 °C** (OM-TA-4, pág. 4-67).

### Sin confirmar en esta sección

- Tipo exacto del CKP y de las sondas del TA (los datos de tipo vienen del JA y de lo habitual).
- Si el TPS del TA es de contacto (potenciómetro) o sin contacto (Hall); en el JA es Hall (JA-EC).
- Cableado del interruptor de presión de aceite (directo al tablero o pasando por el computador).

---

## 7. Ventilador del radiador

### a) Recorrido

1. Un fusible de **40 A** del vano alimenta el «Cooling Fan Relay» (OM-TA-7, pág. 7-65).
2. La bobina del relé se alimenta del fusible 10 A de sensores, después del relé principal (lista «Cooling Fan Relay», págs. 7-66/7-67). **(supuesto)** El computador del motor la cierra a masa.
3. **Quién decide:** según el manual, el ventilador se controla por **temperatura del refrigerante, presión del gas del A/C y velocidad del vehículo**, y puede funcionar con el motor apagado (OM-TA-7, pág. 7-26). El dato de presión del A/C llega por el **presostato** («Dual Pressure Switch», fusible IGN2 10 A del tablero, pág. 7-60).
4. Al cerrarse el relé, la corriente pasa por el motor del ventilador (detrás del radiador) y vuelve a masa por su conector.
5. **Una o dos velocidades:** la tabla del TA muestra **un solo relé de ventilador** y ninguna resistencia de ventilador. Lo más probable es **una sola velocidad** (confianza baja; en el Picanto anterior existía una versión con resistencia para el A/C).

Temperaturas de encendido y apagado: **sin fuente para el TA.** Lo habitual en Hyundai/Kia de esa época es que parta cerca de 95–100 °C y se apague unos grados más abajo, y que funcione siempre con el A/C encendido **(supuesto)**.

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Fusible 40 A y relé del ventilador | `electrical.engine_fuse_box` (relé no modelado aparte) |
| Ventilador | `cooling.fan` |
| Sensor de temperatura del refrigerante | `electronics.sensor_ect` |
| Presostato del A/C | no modelado |
| Computador del motor | `electronics.ecm` |
| Sensor de velocidad | `electronics.sensor_vehicle_speed` |

### c) Fuentes y confianza

- Fusible, relé único y condiciones de mando: OM-TA-7 → **alta**.
- Comando por el computador → **media** (el relé se alimenta del fusible del computador y el manual dice que depende de la temperatura, la presión y la velocidad, datos que tiene el computador).
- Una sola velocidad → **baja**.

### d) Sin confirmar

- Temperaturas de encendido y apagado.
- Si hay segunda velocidad.

---

## 8. Compresor del A/C

### a) Recorrido

1. **Pedido.** Con la llave en ON y el ventilador del habitáculo encendido, el conductor aprieta el botón A/C (OM-TA-4, pág. 4-95). El **módulo de control del A/C** (fusible A/CON 10 A, tablero) genera el pedido de A/C.
2. **Presostato.** **(supuesto)** El pedido pasa por el **presostato doble** («Dual Pressure Switch», fusible IGN2 10 A, OM-TA-7, pág. 7-60), que abre el circuito si la presión del gas es muy baja (falta gas) o muy alta (sobrepresión), y llega al computador del motor. El computador también sabe si el ventilador del habitáculo está encendido (fusible BLOWER 10 A).
3. **Autorización del computador del motor.** **(supuesto, habitual)** El computador sube un poco el ralentí y autoriza el compresor si el motor está en marcha y no hay motivo para cortarlo: acelerador a fondo, motor muy caliente, revoluciones muy altas o muy bajas. El manual menciona que se nota un pequeño cambio de revoluciones cuando el compresor entra y sale (OM-TA-4, pág. 4-96).
4. **Relé del A/C.** El computador cierra a masa la bobina del **relé del A/C** (bobina alimentada por el fusible 10 A de sensores). El contacto del relé se alimenta por su propio fusible **10 A** del vano («PCB Fuse & Relay Box (A/C Relay)», OM-TA-7, págs. 7-66/7-67).
5. **Embrague magnético.** El relé manda 12 V al **embrague electromagnético** de la polea del compresor. El electroimán pega el disco a la polea y el compresor empieza a girar con la correa. La corriente vuelve a masa por el cuerpo del compresor apernado al motor.
6. **Ciclo.** **(supuesto)** Un sensor de temperatura en el evaporador apaga y prende el compresor para que no se congele. Con el A/C encendido, el computador también hace funcionar el ventilador del radiador.

### b) Componentes

| Componente | Id del modelo |
|---|---|
| Panel de mandos del A/C (botón y módulo) | `hvac.control_panel` |
| Fusibles A/CON, IGN2, BLOWER (tablero) | `electrical.interior_fuse_panel` |
| Fusible 10 A y relé del A/C (vano) | `electrical.engine_fuse_box` (relé no modelado aparte) |
| Presostato doble | no modelado |
| Sensor de temperatura del evaporador | no modelado (dentro de `hvac.heater_evaporator_unit`) |
| Computador del motor | `electronics.ecm` |
| Compresor con embrague magnético | `hvac.compressor` (el embrague no está separado) |
| Ventilador del radiador | `cooling.fan` |
| Motor del ventilador del habitáculo | `hvac.blower_motor` |

### c) Fuentes y confianza

- Fusibles, relé del A/C, presostato doble y módulo del A/C: OM-TA-7 → **alta**.
- Orden presostato → computador → relé → embrague → **baja** (lo habitual en Hyundai/Kia; sin diagrama del TA).

### d) Sin confirmar

- Ubicación del presostato en las cañerías.
- Si el TA usa sensor de evaporador (termistor) o termostato de aletas.
- Condiciones exactas de corte del computador.

---

## Piezas que faltan en el modelo y convendría agregar

| Id propuesto | Pieza | Dónde va físicamente | Fuente de la ubicación | Confianza |
|---|---|---|---|---|
| `electrical.ignition_switch` | Chapa de contacto (cilindro de la llave e interruptor LOCK/ACC/ON/START) | Lado derecho de la columna de dirección, bajo el volante | OM-TA-5, pág. 5-4 (figura de posiciones de la llave); catálogos listan el interruptor OE 93110-1R000 para el TA (resumen del buscador, [winparts](https://www.winparts.co.uk/sensors-electronics/ignition-lock-door/ignition-locks-switches/c628/ignition-starter-switch/p1989087.html), página no abierta) | alta (posición en la columna) |
| `electronics.immobilizer_antenna` | Antena del inmovilizador (anillo alrededor del cilindro de la chapa) | Rodeando el cilindro de la llave | OM-TA-4, pág. 4-3/4-4 (transpondedor leído al girar la llave); el anillo en el cilindro es lo habitual **(supuesto)**. Alternativa: dejarla como parte interna de `electronics.immobilizer` | media |
| `electrical.relay_engine_control` | Relé principal del motor | Dentro de la caja de fusibles y relés del vano («PCB Fuse & Relay Box»), por fuera de la batería contra el guardabarros izquierdo | OM-TA-7, págs. 7-62 a 7-67 | alta (que está en esa caja) |
| `electrical.relay_fuel_pump` | Relé de la bomba de bencina #1 | Misma caja del vano | OM-TA-7, págs. 7-66/7-67 | alta |
| `electrical.relay_start` | Relé de partida | Misma caja del vano | OM-TA-7, págs. 7-59 y 7-65 | alta |
| `electrical.relay_cooling_fan` | Relé del ventilador del radiador | Misma caja del vano | OM-TA-7, pág. 7-65 | alta |
| `electrical.relay_ac` | Relé del compresor del A/C | Misma caja del vano | OM-TA-7, págs. 7-66/7-67 | alta |
| `hvac.pressure_switch` | Presostato doble del A/C | En la cañería de alta presión, cerca del condensador al frente **(supuesto)** | Existencia: OM-TA-7, pág. 7-60. Ubicación: sin fuente | alta (existencia); baja (ubicación) |
| `hvac.compressor_clutch` | Embrague magnético del compresor | Cara delantera del compresor, en la polea | Principio general del compresor; puede ser parte interna de `hvac.compressor` | media |
| `electrical.battery_cables` | Cables gruesos de potencia: batería → motor de partida y alternador → caja de fusibles | Del borne positivo, bajando por delante de la caja hacia el motor de partida; del B+ del alternador cruzando el frente del motor hacia la caja | Principio general; recorrido **(supuesto)** | baja (recorrido) |

Notas:

- Los cinco relés se pueden modelar como un solo objeto con partes internas (por ejemplo `electrical.engine_relays`) dentro de `electrical.engine_fuse_box`, si se prefiere no sumar cinco piezas. La posición de cada relé dentro de la caja **no** tiene fuente legible: la figura del manual (OTA070041 y OTA075057/60) existe, pero no la copio aquí.
- El fusible AMS de la tapa del borne positivo puede ir como parte interna de `electrical.battery_terminals`, que ya describe un multifusible en el positivo.
- Sobre la ficha actual de `electronics.clutch_switch` («Habilita la partida»): la función de bloqueo de partida **no está confirmada para el TA**; conviene revisarla en el auto antes de dejarla así.

## Resumen de lo que no se pudo confirmar

- Diagrama eléctrico del TA o del G4LA en el i10/i20: no hay uno abierto en línea. Todo lo que no es «qué fusible protege qué» es inferencia.
- Amperaje del alternador del auto chileno (70 A probable), si el AMS está activo y qué terminales tiene el conector.
- Interruptor de embrague en la partida.
- Quién comanda el relé de partida (computador del motor o inmovilizador).
- Segundos de cebado de la bomba y corte por choque.
- Temperaturas y número de velocidades del ventilador.
- Ubicación del presostato del A/C y del condensador de encendido.

# Circuitos eléctricos de carrocería y confort del Morning TA (EX 1.2L 5MT SPORT, Chile, 2017)

Investigación del 2026-12-13. Explica, circuito por circuito, por dónde va la corriente desde la batería hasta la masa, qué fusible y qué relé atraviesa, qué interruptor da la orden y si interviene el módulo de carrocería. Complementa [research/ta.md](ta.md); no reemplaza lo que dicen hoy las fichas de `data/knowledge/`.

## Fuentes y cómo leer la confianza

| Sigla | Fuente | Qué aporta |
|---|---|---|
| **OM-TA 7** | [Manual del propietario Kia Morning TA, edición Europa 2016, capítulo 7 «Maintenance» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf), págs. 7-54 a 7-67 | Tablas de fusibles con el circuito que protege cada uno, nombres de los relés, rótulo de la caja del vano (figura OTA075058), ubicación de las dos cajas |
| **OM-TA 4** | [Manual del propietario Kia Morning TA 2016, capítulo 4 «Features of your vehicle» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf) | Cómo se comportan luces, intermitentes, balizas, alzavidrios, cierre, alarma, limpiaparabrisas, luces interiores, desempañador, espejos, A/C manual, techo corredizo, encendedor y toma de 12 V; en qué posición de la llave funciona cada uno |
| **OM-TA 2** | [Manual del propietario Kia Morning TA 2016, capítulo 2 «Your vehicle at a glance» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf), págs. 2-2 y 2-3 (figuras OTA010001L y OTA010002) | Dónde están los interruptores: palancas, balizas, encendedor, toma, mandos de la puerta del conductor, caja de fusibles interior |
| **CL-2015** | [Ficha técnica Kia Chile, Morning, diciembre 2015, en el Internet Archive (PDF)](http://web.archive.org/web/20151231100634/http://www.kia.cl:80/modelo/download/0003500012/Morning-ficha-t%C3%A9cnica.pdf) | Equipamiento de la columna «EX 1.2L 5MT SPORT» |
| **CL-2016** | [Ficha técnica Kia Chile, Morning, 2016, en el Internet Archive (PDF)](http://web.archive.org/web/20161119180547/http://www.kia.cl:80/modelo/download/0003500012/Morning-Ficha-T%C3%A9cnica.pdf) | Ídem, confirma lo anterior |
| **SMC** | [startmycar: Kia Picanto 2015 (TA), diagrama de fusibles](https://www.startmycar.com/kia/picanto/info/fusebox/2015) | Numeración F1…F45 de la caja interior y F1…F27 de la del vano. Es una reescritura de terceros de la misma tabla del manual, con traducción automática y algunos amperajes que no cuadran con el manual (por ejemplo, el desempañador). Se usa solo para los números de fusible |

- **Alta:** lo dice el manual TA o la ficha chilena.
- **Media:** se deduce directamente de la tabla de fusibles del manual (por ejemplo, que un relé existe porque tiene fusible propio), o viene de una fuente secundaria del TA.
- **Baja / supuesto:** lo habitual en Hyundai y Kia de 2011 a 2017, sin fuente TA. Va marcado como **supuesto**.

**Lo que no se encontró:** no hay manual de taller ni diagrama eléctrico del TA publicado abiertamente (lo único abierto, en kpicanto.com, es del JA, y [research/ta.md](ta.md) ya lo había descartado). Por eso el manual del propietario es la fuente principal: dice qué fusible alimenta qué pieza y qué relés existen, pero **no dibuja el cableado**. El orden exacto de los pasos (si la masa la da el interruptor o el módulo, por ejemplo) sale del comportamiento que describe el manual más lo habitual de la marca, y va marcado.

**Aviso del manual** (OM-TA 7-54 y 7-58): las tablas cubren todas las versiones europeas del TA (con llave inteligente, ISG, ESC, faro de proyector, calefactor de asientos…). Lo que el auto chileno no trae (llave inteligente, ESC, sensor de luz, asientos calefaccionados, volante calefaccionado, ISG, dirección con módulo aparte del rótulo) aparece en la tabla pero no está instalado. El rótulo real de la tapa manda.

## Lo común a todos los circuitos

### Las dos cajas de fusibles

- **Caja del vano** (`electrical.engine_fuse_box`): junto a la batería, contra el guardabarros izquierdo (OM-TA 2-4 ítem 8; OM-TA 7-54). Tiene el **multifusible** (125 A para el alternador y la caja de relés; 80 A para la dirección eléctrica), fusibles grandes de 30 a 50 A que alimentan a la caja interior y a los relés, y fusibles chicos de 10 a 20 A. Debajo de los fusibles va lo que el manual llama **«PCB Fuse & Relay Box»**: una placa con los relés soldados o enchufados. Ahí están, según la tabla, los relés de **luz alta, luz baja, bocina, bocina de alarma, A/C, ventilador del habitáculo (blower), electroventilador, partida, control del motor y bomba de bencina**. El **relé del desempañador** también cuelga de esta caja (fusible de 40 A). Confianza alta para la lista; media para que todos estén físicamente en la misma caja (el manual dice «PCB Fuse & Relay Box» sin dibujarlo).
- **Caja interior** (`electrical.interior_fuse_panel`): «en el panel del lado del conductor» (OM-TA 7-54), abajo a la izquierda del volante, a la altura de las rodillas (OM-TA 2-2 ítem 16). El manual la llama **«I/P Junction Box»** y dice que dentro van al menos el **relé de luces de posición** (tail lamp relay) y el **relé de alzavidrios**. Además, la tabla nombra relés que se alimentan desde fusibles de esta caja: **cierre y apertura de puertas, apertura del portalón, neblineros delanteros, neblinero trasero, luz interior (room lamp), luz de freno, balizas y la unidad de destellos**. Confianza alta para que existen; **baja** para que estén físicamente dentro de esta caja (es lo habitual, pero el manual solo da sus fusibles).
- Trae un **fusible de memoria** (ROOM1, 10 A) que se puede sacar para guardar el auto mucho tiempo: sin él se apagan aviso sonoro, radio, reloj y luces interiores (OM-TA 7-56).

### Las cuatro alimentaciones según la llave

La llave tiene LOCK, ACC, ON y START. Cada fusible cuelga de una de estas líneas:

| Línea | Cuándo tiene corriente | Fusibles del manual que cuelgan de ella (deducido del nombre y del comportamiento que describe OM-TA 4) |
|---|---|---|
| **Permanente (B+)** | Siempre, con la llave sacada | ROOM1 (memoria), ROOM2, AUDIO, HAZARD, DOOR LOCK, STOP LAMP, S/ROOF, los de la caja del vano para bocina y relés de luces |
| **ACC** | Llave en ACC u ON | ACC (radio, módulo de carrocería, mando de espejos), C/LIGHT (encendedor), P/OUTLET (toma) |
| **ON (IGN1, IGN2)** | Llave en ON y en marcha | IGN1, IGN2, CLUSTER, T/SIG, F/WPR, R/WPR, BLOWER, A/CON, B/UP LAMP, BRAKE SWITCH, IG1_2, IG2_2 |
| **Por relé** | Cuando el relé está cerrado | TAIL LH/RH (relé de posición), H/LP LH/RH (relés de faros), P WDW LH/RH (relé de alzavidrios), HTD MIRR (relé del desempañador) |

Confianza: alta para lo que el manual dice explícitamente (encendedor en ACC u ON, balizas sin llave, alzavidrios y neblineros solo en ON, espejos eléctricos en ACC); **media** para la asignación de cada fusible a una línea, que es deducción.

### El módulo de carrocería (BCM o TACM)

La tabla lo nombra «BCM/TACM» (OM-TA 7-59 a 7-61). En Hyundai y Kia de esa época, **BCM** es el módulo completo y **TACM** («Time and Alarm Control Module») el básico; el auto tiene uno de los dos, no ambos. Cuál lleva la EX Sport chilena: **sin confirmar**. Ver la sección 11.

### Por dónde vuelve la corriente

Todo circuito termina en masa: la carrocería de acero, unida al borne negativo por los cables de masa (`electrical.ground_straps`). Cada ampolleta, motor o relé tiene un cable negro (o un tornillo) que lo une a la lata. El arnés (`electronics.main_wiring_harness`) lleva los cables.

---

## 1. Luces exteriores

### 1.1 Luz baja y luz alta (faro de reflector con ampolleta H4)

**(a) Recorrido**

1. Batería → multifusible → caja del vano. Ahí hay un fusible de 20 A para el **relé de luz baja** y otro de 20 A para el **relé de luz alta**, ambos en la placa de relés del vano (OM-TA 7-66).
2. **Condición:** llave en ON y la perilla de la palanca izquierda en la posición de faros (OM-TA 4-77: «la llave debe estar en ON para encender los faros»). El destello de luces altas (tirar la palanca hacia uno) funciona aunque los faros estén apagados (OM-TA 4-78).
3. La **palanca de luces** (perilla al extremo de la palanca izquierda de la columna; OM-TA 2-3 ítem 4) cierra el circuito de la bobina del relé de baja. Empujar la palanca hacia adelante pasa de baja a alta. **Supuesto:** la palanca da la masa a la bobina del relé de manera directa, sin pasar por el módulo. Lo sugiere que los faros exigen ON y que el TA no ofrece luces automáticas en Chile; en el TA el módulo de carrocería solo intervendría en el «escort» (faros encendidos 20 minutos tras sacar la llave, OM-TA 4-75), que es «si equipa».
4. El relé cerrado manda la corriente a **un fusible por lado**: en el rótulo del vano hay dos de 10 A marcados LH y RH junto al dibujo de un faro, y en la caja interior otros dos (H/LP LH 10 A y H/LP RH 10 A). **Supuesto:** un par es de la luz baja y el otro de la alta. El manual no dice cuál es cuál.
5. Fusible → filamento correspondiente de la **ampolleta H4** (55 W baja, 60 W alta) dentro de cada foco → masa en la carcasa del foco o en la lata.
6. La luz testigo azul de alta del tablero toma corriente de un fusible de 10 A del vano que también alimenta el relé de alta y el faro derecho (OM-TA 7-65).

Por qué hay relé: la palanca solo maneja una corriente chica; el relé, que está cerca de la batería, deja pasar los casi 10 A de los dos faros sin que esa corriente suba hasta el volante.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Batería y bornes | `electrical.battery`, `electrical.battery_terminals` |
| Caja del vano con relés de alta y baja | `electrical.engine_fuse_box` (relés no modelados por separado) |
| Caja interior (fusibles H/LP LH y RH) | `electrical.interior_fuse_panel` |
| Palanca de luces (izquierda de la columna) | no modelado (hoy se apunta a `steering.column`) |
| Faros izquierdo y derecho con ampolleta H4 | `lighting.headlamp_left`, `lighting.headlamp_right` |
| Testigo de alta | `electronics.instrument_cluster` |
| Masa | `electrical.ground_straps` |

**(c) Fuentes y confianza:** OM-TA 7-62, 7-65 y 7-66 (rótulo y tablas del vano), 7-59 a 7-61 (tabla interior), OM-TA 4-75 a 4-78 (manejo). Alta para fusibles, relés y condición de ON; media para el orden de los pasos; baja para qué par de fusibles es de la baja y cuál de la alta.

**(d) Sin confirmar:** si la palanca va directo al relé o pasa por el módulo de carrocería; qué fusible por lado corresponde a cada filamento; si el auto chileno tiene el «escort» de faros.

### 1.2 Luces de posición, patente e iluminación del tablero

**(a) Recorrido**

1. Batería → fusible de 50 A del vano → caja interior, donde está el **relé de luces de posición** («Tail Lamp Relay», dentro del «I/P Junction Box», OM-TA 7-65).
2. **Condición:** perilla en posición de luces de posición o de faros. **Funciona sin llave**, pero el módulo las apaga solo al sacar la llave y abrir la puerta del conductor («battery saver», OM-TA 4-75). Para que queden encendidas hay que apagarlas y volver a encenderlas con la puerta abierta.
3. La palanca avisa al **módulo de carrocería**, y este cierra el relé de posición. Que el módulo pueda apagarlas por su cuenta (battery saver) indica que la bobina del relé la maneja el módulo y no la palanca directamente. Confianza media.
4. El relé alimenta dos fusibles de 10 A: **TAIL LH** (posición trasera izquierda, patente, luz del parachoques trasero, posición del faro izquierdo, tablero) y **TAIL RH** (lo mismo del lado derecho más la iluminación de interruptores, «ILL.+»). La tabla del manual tiene una errata: repite «LH» en la línea de TAIL RH.
5. Cada fusible → ampolleta W5W de posición en cada faro, filamento chico de la P21/5W en cada foco trasero, las dos W5W de la patente, la luz roja del parachoques trasero si es de posición → masa.
6. El mismo circuito enciende la luz de fondo de la radio original, del panel del A/C y de los interruptores. Las luces del tablero de instrumentos además exigen la llave en ON (OM-TA 4-76).

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Caja interior con el relé de posición y los fusibles TAIL | `electrical.interior_fuse_panel` |
| Módulo de carrocería | `electronics.bcm` |
| Palanca de luces | no modelado |
| Posición en los faros | `lighting.headlamp_left`, `lighting.headlamp_right` |
| Posición traseras | `lighting.tail_lamp_left`, `lighting.tail_lamp_right` |
| Luz roja del parachoques trasero | `lighting.rear_bumper_lamp_left`, `lighting.rear_bumper_lamp_right` |
| Luces de patente | `lighting.license_plate_lamps` |
| Iluminación del tablero y de la radio | `electronics.instrument_cluster`, `electronics.head_unit`, `hvac.control_panel` |

**(c) Fuentes y confianza:** OM-TA 7-59, 7-65; OM-TA 4-75 y 4-76. Alta para fusibles, relé y battery saver; media para que el módulo maneje la bobina.

**(d) Sin confirmar:** si la luz roja del parachoques trasero del auto chileno es posición, reflector o neblinero (ver 1.4).

### 1.3 Neblineros delanteros

**(a) Recorrido**

1. Batería → fusible **F/FOG 15 A** de la caja interior → contacto del **relé de neblineros delanteros** (OM-TA 7-60).
2. **Condición:** llave en ON **y** luces de posición encendidas (OM-TA 4-80).
3. El interruptor de neblineros es un anillo giratorio de la misma palanca izquierda (OM-TA 4-80, «fog light switch (1)»). **Supuesto:** la bobina del relé toma corriente del circuito de posición y el anillo le da la masa; así, si se apagan las posiciones, se apagan los neblineros. Es el esquema habitual de Kia, y explica la condición del manual.
4. Relé cerrado → los dos neblineros (ampolleta H27W/1, «GE881», de 27 W) → masa. Testigo verde en el tablero.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Caja interior (F/FOG, relé) | `electrical.interior_fuse_panel` |
| Anillo de neblineros en la palanca izquierda | no modelado |
| Neblineros | `lighting.fog_lamp_front_left`, `lighting.fog_lamp_front_right` |
| Testigo | `electronics.instrument_cluster` |

**(c) Fuentes y confianza:** OM-TA 7-60, 4-80, 7-69; neblineros de serie en la EX Sport según CL-2015. Alta para fusible, relé y condiciones; baja para el cableado de la bobina y para que el relé esté dentro de la caja interior.

**(d) Sin confirmar:** dónde está físicamente el relé.

### 1.4 Neblinero trasero

El TA lo tiene «si equipa», con fusible R/FOG 10 A, su propio relé y un segundo anillo en la palanca; solo enciende con la llave en ON y los faros encendidos (OM-TA 4-81, 7-60). **Ni CL-2015 ni CL-2016 lo nombran.** Las dos lámparas de las esquinas bajas del parachoques trasero (roja arriba, transparente abajo; [research/ta.md](ta.md) §5) son probablemente posición o reflector más retroceso. Confianza **baja** de que el auto chileno no lo traiga: se confirma mirando si la palanca tiene un segundo anillo con el símbolo de neblinero trasero o si hay testigo ámbar de neblinero trasero en el tablero.

| Componente | Id del modelo |
|---|---|
| Lámpara roja del parachoques (si fuera neblinero) | `lighting.rear_bumper_lamp_left`, `lighting.rear_bumper_lamp_right` |
| Relé y fusible R/FOG | `electrical.interior_fuse_panel` |

### 1.5 Intermitentes y balizas

**(a) Recorrido de los intermitentes**

1. Llave en ON (OM-TA 4-79: «la llave debe estar en ON para que funcionen los intermitentes») → fusible **T/SIG 10 A**. Fuera de Europa, este fusible va al **interruptor de balizas** y no a la palanca (OM-TA 7-61: «Multifunction Switch (Europe), Hazard Switch (Except Europe)»).
2. Con las balizas apagadas, el interruptor de balizas deja pasar esa corriente hacia la **unidad de destellos** («Flasher Unit»).
3. La unidad de destellos corta y conecta la corriente, más o menos una vez y media por segundo.
4. La corriente intermitente llega a la **palanca de intermitentes** (la misma palanca izquierda, hacia arriba o abajo), que la manda al lado elegido.
5. De ahí a las tres luces de ese lado: el intermitente del faro (PY21W), el del espejo (WY5W o LED) y el del foco trasero (P21W, ámbar) → masa. La flecha verde del tablero se enciende al mismo ritmo.
6. Si una ampolleta se quema, el destello se pone más rápido (OM-TA 4-79). Eso es típico de una unidad de destellos que mide corriente, y confirma que es una pieza aparte y no un programa del módulo.
7. Toque corto de la palanca: 3 destellos de cambio de pista, «si equipa» (OM-TA 4-79); si existe, lo cuenta el módulo o la propia unidad.

**(a) Recorrido de las balizas**

1. Batería → fusible **HAZARD 15 A** (permanente) → **interruptor de balizas** (botón en lo alto del centro del tablero, sobre la radio; OM-TA 2-3 ítem 7) y **relé de balizas** («Hazard Relay»).
2. **Condición: ninguna.** Funcionan sin llave (OM-TA 4-74).
3. Al apretarlo, el interruptor manda corriente permanente a la unidad de destellos y conecta **ambos lados** a la vez.
4. Los seis intermitentes destellan → masa.
5. **El módulo de carrocería usa el mismo circuito** para avisar con destellos: uno al cerrar con el control, dos al abrir, y destellos continuos si se dispara la alarma (OM-TA 4-6, 4-13). **Supuesto:** lo hace a través del «Hazard Relay», que la tabla nombra junto a la unidad de destellos.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusibles T/SIG y HAZARD | `electrical.interior_fuse_panel` |
| Interruptor de balizas (centro del tablero) | no modelado |
| Unidad de destellos y relé de balizas | no modelado |
| Palanca de intermitentes | no modelado |
| Intermitentes delanteros | `lighting.turn_signal_front_left`, `lighting.turn_signal_front_right` |
| Intermitentes de los espejos | `lighting.side_repeater_left`, `lighting.side_repeater_right` |
| Intermitentes traseros (en el foco) | `lighting.tail_lamp_left`, `lighting.tail_lamp_right` |
| Módulo (destellos de confirmación) | `electronics.bcm` |
| Flechas del tablero | `electronics.instrument_cluster` |

**(c) Fuentes y confianza:** OM-TA 7-60, 7-61; OM-TA 4-74, 4-79; OM-TA 4-6 y 4-13. **Alta** para que la unidad de destellos es una pieza aparte del módulo (el manual las nombra por separado y describe el destello rápido por ampolleta quemada); alta para fusibles y condiciones; media para el orden interruptor de balizas → destellos → palanca (es el que describe la nota «Except Europe»).

**(d) Sin confirmar:** dónde está físicamente la unidad de destellos (lo habitual en Kia de esa época es enchufada en la caja interior o detrás del interruptor de balizas); si el auto chileno trae el triple destello.

### 1.6 Luces de freno

**(a) Recorrido**

1. Batería → fusible **STOP LAMP 15 A** de la caja interior (OM-TA 7-60). **Supuesto:** es permanente; en Kia la luz de freno se enciende aunque el auto esté apagado.
2. **Condición:** pisar el pedal de freno.
3. El **interruptor del pedal** (un émbolo detrás del brazo del pedal) cierra el contacto.
4. La corriente va a las dos luces de freno (filamento grande de la P21/5W en cada foco trasero) y a la **tercera luz de freno** bajo el alerón → masa.
5. El mismo interruptor tiene un segundo contacto que avisa al computador del motor y al ABS que se está frenando (fusibles BRAKE SWITCH 10 A e IGN1, OM-TA 7-59 y 7-61).
6. La tabla nombra un «Stop Lamp Relay». **Supuesto:** es de las versiones con ESC o asistente de partida en pendiente, que encienden la luz de freno sin pedal; la EX Sport chilena no tiene ESC (CL-2015), así que probablemente no lo trae.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible STOP LAMP | `electrical.interior_fuse_panel` |
| Pedal e interruptor de luz de freno | `brakes.pedal_stop_switch` |
| Luces de freno en los focos | `lighting.tail_lamp_left`, `lighting.tail_lamp_right` |
| Tercera luz de freno | `lighting.high_mount_stop_lamp` |
| Señal al ECM | `electronics.ecm` |

**(c) Fuentes y confianza:** OM-TA 7-59 a 7-61, 7-73. Alta para fusibles e interruptor; media para el recorrido; baja para el relé.

**(d) Sin confirmar:** si el fusible STOP LAMP es permanente o de ON en el TA.

### 1.7 Luces de retroceso

**(a) Recorrido**

1. Llave en ON → fusible **B/UP LAMP 10 A** (hay uno en cada caja; la del vano además alimenta tablero, módulo y luces del parachoques, OM-TA 7-61 y 7-66).
2. **Condición:** llave en ON y marcha atrás puesta.
3. El **interruptor de retroceso**, atornillado arriba de la caja de cambios, se cierra cuando la palanca entra en reversa.
4. La corriente va a las dos luces de retroceso (W16W). En el facelift están en las lámparas bajas del parachoques trasero, la parte transparente ([research/ta.md](ta.md) §5; la tabla del vano dice «Back-Up Lamp LH/RH») → masa.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible B/UP LAMP | `electrical.engine_fuse_box`, `electrical.interior_fuse_panel` |
| Interruptor de retroceso | `electronics.backup_lamp_switch` |
| Luces de retroceso | `lighting.rear_bumper_lamp_left`, `lighting.rear_bumper_lamp_right` |

**(c) Fuentes y confianza:** OM-TA 7-61, 7-65, 7-66. Alta.

**(d) Sin confirmar:** si el auto tiene una o dos luces de retroceso (algunos mercados usan una sola). Se ve en el parachoques.

### 1.8 Luces diurnas (DRL)

El TA las tiene «si equipa». Las maneja el **módulo de carrocería** a través del fusible **DRL 10 A**, que en la tabla protege solo al «BCM/TACM» (OM-TA 7-60). Se apagan al encender posición o faros y con el motor apagado o en ACC (OM-TA 4-76). En el faro de reflector (Tipo B) la diurna iría en el hueco del neblinero, o combinada con él (OM-TA 7-69 ítem 4). **CL-2015 y CL-2016 no las nombran**, y el auto trae neblineros en ese hueco: lo más probable es que **no tenga diurnas**. Confianza media (ya anotado en [research/ta.md](ta.md) §8). No hay pieza que agregar.

---

## 2. Luces interiores

**(a) Recorrido**

1. Batería → fusible **ROOM1 10 A** (el fusible de memoria, permanente). Alimenta la luz del maletero, el módulo, el tablero, el interruptor de «llave puesta y puerta abierta» y, en los autos con techo corredizo, la **consola del techo** con las luces de lectura (OM-TA 7-59: «Overhead Console Lamp (With Sunroof)»).
2. Batería → fusible **ROOM2 10 A** → **relé de luz interior** («Room Lamp Relay», OM-TA 7-61).
3. **Condición:** siempre. El interruptor de cada luz tiene tres posiciones: apagada, puerta (DOOR) y encendida (OM-TA 4-87 y 4-88).
4. En posición DOOR, la luz busca su masa a través de los **interruptores de puerta**: cuando se abre cualquier puerta, el interruptor se cierra.
5. El **módulo de carrocería** controla los tiempos (OM-TA 4-87 y 4-88):
   - Al abrir con el control remoto, las luces se encienden unos 30 segundos.
   - Al cerrar la puerta, se apagan de a poco en unos 30 segundos; de inmediato si se pone la llave en ON o se cierra con seguro.
   - Con una puerta abierta y la llave en ACC o sacada, se apagan solas a los **20 minutos**. Con la llave en ON quedan encendidas.
   - **Supuesto:** el apagado gradual y el de 20 minutos los hace el módulo a través del relé de luz interior, que le corta la corriente a las ampolletas.
6. **Luces de lectura:** se encienden apretando la mica, sin importar la puerta (W10W, OM-TA 7-75).
7. **Luz del maletero:** se enciende mientras el portalón está abierto, por un interruptor en la chapa del portalón (OM-TA 4-89); ampolleta tubular de 5 W.
8. **Luz de la guantera:** interruptor propio al abrirla (OM-TA 4-89). La guantera iluminada está en CL-2015.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusibles ROOM1 y ROOM2, relé de luz interior | `electrical.interior_fuse_panel` |
| Módulo (tiempos) | `electronics.bcm` |
| Consola del techo con luces de lectura | `lighting.interior_lamps` |
| Luz de techo | `lighting.dome_lamp` |
| Luz del maletero | `lighting.interior_lamps` (hoy va dentro de la misma pieza) |
| Interruptores de puerta | no modelado |
| Interruptor de la chapa del portalón | no modelado (`exterior.tailgate` lo contiene) |
| Luz de la guantera | no modelado (`body.glove_box`) |

**(c) Fuentes y confianza:** OM-TA 4-86 a 4-89; OM-TA 7-59, 7-61, 7-75. Alta para comportamiento, tiempos y fusibles; media para el papel del relé.

**(d) Sin confirmar:** dónde están los interruptores de puerta del TA. En Kia de esa época, los delanteros suelen estar en la chapa y no en un botón del pilar; sin fuente TA. Tampoco hay fuente sobre la posición exacta de la luz de techo cuando hay techo corredizo: el modelo la pone detrás del techo corredizo; el manual solo dice que la tabla distingue «Room Lamp (W/O Sunroof)» de «Overhead Console Lamp (With Sunroof)», lo que sugiere que **con techo corredizo puede no haber luz de techo separada**. Hay que confirmarlo en el auto.

---

## 3. Alzavidrios

**Respuesta sobre los traseros: son eléctricos.** CL-2015 y CL-2016 dicen «**Alzavidrios eléctricos totales: SI**» en la columna EX 1.2L 5MT SPORT (y en todas las versiones 1.2). La figura de los mandos de la puerta del conductor (OM-TA 2-2, ítems 3 y 4; OM-TA 4-21) muestra cuatro botones y el de bloqueo. Confianza **alta**. Así se dibujaron en el modelo, y queda resuelta esa duda de [research/ta.md](ta.md) §8.

**(a) Recorrido**

1. Batería → fusible de 50 A del vano → caja interior, donde está el **relé de alzavidrios** (OM-TA 7-65: «I/P Junction Box (…, Power Window Relay)»).
2. **Condición:** llave en ON. Siguen funcionando **unos 30 segundos** después de sacar la llave o pasarla a ACC, salvo que se abra una puerta delantera («si equipa», OM-TA 4-22).
3. La bobina del relé se alimenta del fusible **IGN2 10 A** (que nombra al «I/P Junction Box (Power Window Relay)»). **Supuesto:** los 30 segundos los cuenta el módulo de carrocería, que mantiene el relé cerrado.
4. El relé cerrado alimenta dos fusibles de 25 A: **P WDW LH** (interruptor trasero izquierdo y botonera del conductor) y **P WDW RH** (trasero derecho, botonera y copiloto).
5. La **botonera del conductor**, en el apoyabrazos de su puerta, tiene los cuatro botones y el **bloqueo** (OM-TA 2-2 ítems 3 y 4). Cada interruptor invierte la polaridad hacia el motor: en reposo, los dos cables del motor están a masa; al subir, uno recibe +12 V; al bajar, el otro. Así el mismo motor gira en un sentido o en el otro.
6. **Interruptores de cada puerta:** su corriente pasa por la botonera del conductor. Con el bloqueo apretado, fuera de Europa quedan anulados **los del copiloto y los traseros**, y el conductor tampoco puede mover esos vidrios desde su botonera (OM-TA 4-24, versión «Except Europe»).
7. Motor del alzavidrios dentro de cada puerta → mueve el vidrio con su mecanismo → vuelve a masa por el interruptor.
8. **Bajada automática del conductor:** el manual trae dos variantes «si equipa»: solo bajada automática (segundo tope de la tecla) o subida y bajada automáticas con **antipellizco** (retrocede unos 30 cm si encuentra resistencia). La segunda usa un **módulo de seguridad del alzavidrios del conductor** con su fusible **SAFETY P/WDW 25 A** (OM-TA 4-22 y 4-23; 7-59). La ficha chilena no dice cuál trae; lo habitual en las versiones sin antipellizco es solo bajada automática. **Sin confirmar**: se ve en la tecla del conductor (dice «AUTO»; si sube sola al tirarla hasta el segundo tope, tiene el módulo).

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible de 50 A | `electrical.engine_fuse_box` |
| Relé de alzavidrios, fusibles P WDW, IGN2 | `electrical.interior_fuse_panel` |
| Botonera del conductor con bloqueo | no modelado (va en `body.door_trim_front_left`) |
| Interruptores del copiloto y traseros | no modelado (en `body.door_trim_front_right`, `body.door_trim_rear_left`, `body.door_trim_rear_right`) |
| Motores y mecanismos | `body.window_regulator_front_left`, `body.window_regulator_front_right`, `body.window_regulator_rear_left`, `body.window_regulator_rear_right` |
| Vidrios | `exterior.window_front_left`, `exterior.window_front_right`, `exterior.window_rear_left`, `exterior.window_rear_right` |
| Módulo (30 segundos) | `electronics.bcm` |

**(c) Fuentes y confianza:** CL-2015, CL-2016 (eléctricos en las 4 puertas); OM-TA 4-21 a 4-24; OM-TA 7-59, 7-60, 7-65. Alta para el equipamiento, los fusibles, el relé y el bloqueo; media para la inversión de polaridad (es el esquema estándar de motores de alzavidrios de imán permanente); baja para quién cuenta los 30 segundos.

**(d) Sin confirmar:** si la tecla del conductor es solo de bajada automática o también de subida con antipellizco.

---

## 4. Cierre centralizado, control remoto y alarma

**(a) Recorrido**

1. Batería → fusible **DOOR LOCK 20 A** (permanente) → **relé de cierre** y **relé de apertura** de puertas, y **relé de apertura del portalón** (OM-TA 7-59).
2. **Quién da la orden** (cualquiera de estos, OM-TA 4-6 y 4-15 a 4-18):
   - el **control remoto** (botones de cerrar y abrir; alcance unos 10 m; no funciona con la llave puesta);
   - la **llave en la chapa del conductor**: al girarla, cierra o abre las cuatro puertas («si equipa»);
   - el **interruptor de cierre centralizado** de la puerta del conductor (OM-TA 2-2 ítem 2, «si equipa»);
   - el **cierre por velocidad**: traba todo pasando 15 km/h y destraba al apagar y sacar la llave («si equipa», OM-TA 4-18);
   - la **apertura por choque**: si se inflan los airbags, destraba todo («si equipa», OM-TA 4-18).
3. Todas esas órdenes llegan al **módulo de carrocería**, que activa por un instante el relé de cierre o el de apertura. **Supuesto:** el receptor del control remoto va **dentro del mismo módulo** o pegado a él; no hay fuente TA sobre su ubicación, y en los Kia chicos de esa época suele estar integrado.
4. El relé manda un pulso de +12 V a los **motores de las chapas** de las cuatro puertas (y del portalón, en el tipo B), por un cable; el otro cable queda a masa por el otro relé en reposo. Para abrir se invierten los papeles. El motor mueve el seguro y se apaga.
5. **Portalón:** en el tipo A se traba y destraba con la llave; en el tipo B, junto con las puertas, y con un botón del control apretado más de un segundo se destraba solo el portalón (OM-TA 4-19). El relé de apertura del portalón es para eso.
6. **Destellos de confirmación:** uno al cerrar (solo si puertas, capó y portalón están cerrados) y dos al abrir. Si no se abre ninguna puerta, vuelve a trabar a los 30 segundos (OM-TA 4-6).
7. **Protecciones:** con la llave puesta y una puerta delantera abierta, no traba. Si se acciona muchas veces seguidas, el sistema se bloquea un rato para no quemarse (OM-TA 4-15 y 4-16).

**Alarma:** el TA la trae «si equipa» (OM-TA 4-12 a 4-14): se arma al cerrar con el control con puertas, capó y portalón cerrados, y si se abre algo sin el control suena la bocina y destellan las balizas unos 30 segundos. Necesita sensores de puerta, de portalón y **de capó**, y usa el **relé de bocina de alarma** de la caja del vano («Burglar Alarm Horn Relay», OM-TA 7-66). **CL-2015 y CL-2016 no la nombran**; solo dicen «Keyless» e «Inmovilizador». Confianza **media** de que el auto chileno **no trae alarma** de fábrica. Se confirma con la etiqueta «WARNING / SECURITY SYSTEM» que el manual dice que llevan los autos con alarma (OM-TA 4-12).

**Inmovilizador:** es un circuito aparte (antena en la chapa de encendido y computador del motor), no pasa por el cierre centralizado.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible DOOR LOCK y relés de cierre, apertura y portalón | `electrical.interior_fuse_panel` |
| Módulo de carrocería (y receptor, supuesto) | `electronics.bcm` |
| Receptor del control remoto | no modelado (supuesto: dentro de `electronics.bcm`) |
| Interruptor de cierre centralizado y seguro de la puerta del conductor | no modelado (en `body.door_trim_front_left`) |
| Chapas con su motor | `body.door_latch_front_left`, `body.door_latch_front_right`, `body.door_latch_rear_left`, `body.door_latch_rear_right` |
| Motor del portalón | no modelado (dentro de `exterior.tailgate`) |
| Puertas en general | `body.doors_locks_hinges` |
| Balizas de confirmación | ver 1.5 |
| Bocina de la alarma, si existe | `electrical.horn` |
| Inmovilizador | `electronics.immobilizer` |

**(c) Fuentes y confianza:** OM-TA 4-6, 4-12 a 4-19; OM-TA 7-59, 7-66; CL-2015 (cierre centralizado y Keyless solo en la Sport). Alta para fusibles, relés, órdenes y comportamiento; media para la ausencia de alarma; baja para la ubicación del receptor.

**(d) Sin confirmar:** si el auto tiene el interruptor de cierre centralizado en la puerta del conductor (el manual lo marca «si equipa»); qué tipo de portalón tiene (A, con chapa de llave, o B, sin chapa); si trae cierre por velocidad; dónde está el receptor.

---

## 5. Limpiaparabrisas y lavaparabrisas

**(a) Recorrido del limpiaparabrisas delantero**

1. Llave en ON (OM-TA 4-84) → fusible **F/WPR 25 A** de la caja interior → **palanca derecha** de la columna y motor. Un segundo fusible de 10 A en el vano también alimenta motor y palanca (OM-TA 7-60 y 7-66).
2. Posiciones de la palanca (OM-TA 4-83 y 4-84): pasada única (MIST), apagado, **intermitente** (INT, con perilla para ajustar el intervalo), **lenta** (LO) y **rápida** (HI).
3. **Lenta y rápida:** la palanca manda +12 V directo a una de dos escobillas del motor: una da velocidad normal y la otra, velocidad alta → masa del motor.
4. **Intermitente:** algo tiene que contar el intervalo. **Supuesto:** lo hace el módulo de carrocería (que lee la perilla de intervalo) o un temporizador dentro de la palanca, activando la velocidad lenta por una pasada. La tabla no nombra ningún relé de limpiaparabrisas.
5. **Parada automática:** el motor tiene un **interruptor de leva** que, al soltar la palanca, mantiene la corriente hasta que las plumillas llegan abajo y recién ahí corta. Por eso siempre se detienen en reposo. Es un componente interno del motor.
6. Motor bajo la rejilla del torpedo → varillaje → las dos plumillas (550 mm conductor, 400 mm copiloto).

**(a) Recorrido del lavaparabrisas**

1. Con la palanca apagada, tirarla hacia uno → +12 V a la **bomba del lavador delantero** → masa. El chorro sale y las plumillas dan 1 a 3 pasadas (OM-TA 4-85), lo que indica que la palanca o el módulo también pide unas pasadas al motor.
2. **Depósito:** boca en la esquina delantera derecha del vano (OM-TA 4-85; 2-4 ítem 7). La bomba va abajo, en el depósito.

**(a) Recorrido del limpiaparabrisas trasero**

1. Llave en ON → fusible **R/WPR 15 A** → **perilla al extremo de la palanca derecha** (OM-TA 4-86) → motor trasero dentro del portalón → masa. Posiciones: lavar con pasadas, encendido continuo, apagado.
2. Tiene su propia parada automática en el motor.
3. **Lavador trasero:** la evidencia es que el TA tiene **dos bombas** en el depósito, una delantera y otra trasera. Un desarmadero lista la delantera como «Ruitensproeierpomp voor», con número 98510-2S000, para un TA 1.2 de 2012, y aparte una bomba trasera del mismo auto ([Japoto Parts, bomba de lavaparabrisas delantera, Kia Picanto 1.2 2012](https://japotoparts.com/en/part/kia/picanto/windscreen+washer+pump/20987536)). Confianza **baja-media**: muchos Kia usan una sola bomba que gira en dos sentidos; aquí la fuente secundaria indica dos.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusibles F/WPR, R/WPR | `electrical.interior_fuse_panel` |
| Fusible de 10 A del limpiaparabrisas | `electrical.engine_fuse_box` |
| Palanca derecha (limpia y lava) | no modelado |
| Motor delantero con parada automática y varillaje | `body.wiper_motor_linkage` |
| Plumillas delanteras | `body.wiper_front_left`, `body.wiper_front_right` |
| Plumilla trasera | `body.wiper_rear` |
| Motor trasero | no modelado (dentro de `exterior.tailgate`; hoy se asume dentro de `body.wiper_rear`) |
| Depósito | `body.washer_reservoir` |
| Bombas delantera y trasera | no modelado |
| Módulo (intermitencia, supuesto) | `electronics.bcm` |

**(c) Fuentes y confianza:** OM-TA 4-83 a 4-86; OM-TA 7-60, 7-61, 7-66; limpiaparabrisas trasero de serie según CL-2015; plumillas, ver [research/ta.md](ta.md) §6. Alta para fusibles, posiciones y condición de ON; media para escobillas y parada automática (es como funcionan todos los motores de limpiaparabrisas de este tipo); baja para quién maneja la intermitencia y para las dos bombas.

**(d) Sin confirmar:** quién cuenta la intermitencia; una o dos bombas.

---

## 6. Desempañador de luneta, espejos calefaccionados y espejos eléctricos

**(a) Recorrido del desempañador**

1. Batería → fusible de **40 A** del vano → **relé del desempañador** («Rear Defogger Relay», OM-TA 7-65).
2. **Condición:** motor en marcha (OM-TA 4-90). En la práctica, llave en ON.
3. El **botón del desempañador** está en el panel del A/C (OM-TA 4-91 ítem 6). Al apretarlo, el **temporizador del desempañador** («Rear Defogger Timer», alimentado por IGN2, OM-TA 7-60) cierra el relé y enciende la luz del botón. **Supuesto:** ese temporizador es una función del módulo de carrocería o un relé temporizado aparte; el manual solo lo nombra.
4. El relé manda la corriente a los **hilos calefactores pegados en la luneta** (una resistencia) → masa en el otro costado del vidrio.
5. Se apaga solo a los **20 minutos**, al apagar la llave o al apretar de nuevo (OM-TA 4-90).

**(a) Espejos calefaccionados**

1. Del mismo relé sale el fusible **HTD MIRR 10 A** → resistencia detrás del vidrio de cada espejo → masa (OM-TA 7-59). Se encienden **a la vez que el desempañador** (OM-TA 4-90). La EX Sport los trae: «Espejos exteriores eléctricos y calefaccionados» (CL-2015). La tabla dice que HTD MIRR también avisa al computador del motor y al panel del A/C; **supuesto:** para que el motor suba un poco el ralentí por la carga extra.

**(a) Espejos eléctricos (ajuste y abatimiento)**

1. Llave en ACC u ON (OM-TA 4-40) → fusible **ACC 10 A** (nombra al «Power Outside Mirror Switch», OM-TA 7-61) → **mando de los espejos** en la puerta del conductor (OM-TA 2-2 ítem 5): una palanca elige izquierdo o derecho y una tecla de cuatro puntos los mueve.
2. Cada espejo tiene **dos motorcitos** (arriba y abajo, izquierda y derecha). El mando invierte la polaridad igual que en los alzavidrios.
3. **Abatimiento eléctrico:** botón aparte en la misma puerta (OM-TA 2-2 ítem 6; 4-41). Un apretón pliega y otro despliega; un tercer motor en cada espejo. La EX Sport lo trae: «abatibles eléctricamente» (CL-2015). **Supuesto:** comparte la alimentación del mando de espejos; la tabla no le da fusible propio. El manual advierte que el espejo eléctrico funciona incluso con la llave apagada (OM-TA 4-41), lo que contradice en parte lo de ACC: probablemente se refiere al abatimiento.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible de 40 A y relé del desempañador | `electrical.engine_fuse_box` |
| Fusibles HTD MIRR y ACC | `electrical.interior_fuse_panel` |
| Botón del desempañador | `hvac.control_panel` |
| Temporizador | no modelado (supuesto: en `electronics.bcm`) |
| Luneta con hilos calefactores | `exterior.rear_window` |
| Espejos (motores, resistencia, intermitente) | `exterior.mirror_left`, `exterior.mirror_right` |
| Mando de espejos y botón de abatimiento | no modelado (en `body.door_trim_front_left`) |

**(c) Fuentes y confianza:** OM-TA 4-39 a 4-41, 4-90, 4-91; OM-TA 7-59 a 7-61, 7-65; CL-2015. Alta para el equipamiento, el relé, los fusibles y los 20 minutos; media para el temporizador; baja para la alimentación del abatimiento.

**(d) Sin confirmar:** si el temporizador es del módulo; de qué fusible cuelga el abatimiento.

---

## 7. Ventilador de la calefacción y A/C manual

**(a) Recorrido del ventilador (blower)**

1. Batería → fusible de **40 A** del vano → contacto del **relé del ventilador** («Blower Relay», en la placa de relés del vano, OM-TA 7-65).
2. **Condición:** llave en ON (OM-TA 4-96: «la llave debe estar en ON para que funcione el ventilador»).
3. Llave en ON → fusible **BLOWER 10 A** de la caja interior → bobina del relé, interruptor del ventilador y resistencia (OM-TA 7-59). El relé se cierra.
4. Relé → **motor del ventilador** (detrás de la guantera, lado copiloto) → sale por su cable de masa hacia la **resistencia de velocidades** → **perilla del ventilador** (OM-TA 4-91 ítem 3) → masa.
5. **Cómo cambia la velocidad:** la resistencia tiene varios tramos. En las velocidades bajas, la corriente atraviesa más tramos y el motor gira lento; en la más alta, la perilla da masa directa, sin resistencia. En 0 no hay masa y el motor queda quieto. **Supuesto:** el blower del TA tiene **4 velocidades** y el esquema es el estándar de Hyundai y Kia (resistencia con masa por el interruptor). El manual solo dice «girar a la derecha para más velocidad».
6. **Supuesto de ubicación:** la resistencia va atornillada a la caja del ventilador, junto al motor, dentro del flujo de aire para que se enfríe.

**(a) Recorrido del A/C**

1. Llave en ON → fusible **A/CON 10 A** → **panel del A/C** (OM-TA 7-59).
2. **Condición:** llave en ON, ventilador encendido y botón A/C apretado (luz encendida, OM-TA 4-96). **Supuesto:** con el ventilador en 0 el A/C no se enciende (es lo habitual).
3. El panel avisa al **computador del motor**, que revisa el **interruptor de doble presión** del gas (fusible IGN2) y la temperatura del motor.
4. Si todo está bien, el computador cierra el **relé del A/C** de la caja del vano (fusible de 10 A, OM-TA 7-66), que alimenta el **embrague magnético del compresor** → masa. También ordena el electroventilador del radiador.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible de 40 A, relé del ventilador, relé del A/C | `electrical.engine_fuse_box` |
| Fusibles BLOWER y A/CON | `electrical.interior_fuse_panel` |
| Panel del A/C (perilla del ventilador, botón A/C, botón del desempañador) | `hvac.control_panel` |
| Motor del ventilador | `hvac.blower_motor` |
| Resistencia de velocidades | no modelado |
| Caja de calefacción | `hvac.heater_evaporator_unit` |
| Computador del motor | `electronics.ecm` |
| Compresor (embrague magnético) | `hvac.compressor` |
| Interruptor de doble presión | no modelado (en `hvac.refrigerant_lines`) |
| Electroventilador | `cooling.fan` |

**(c) Fuentes y confianza:** OM-TA 4-91 a 4-96; OM-TA 7-59, 7-60, 7-65, 7-66. Alta para fusibles, relés, condición de ON y que el A/C pasa por el computador del motor (la tabla pone el relé del A/C en la placa del vano, alimentado por el fusible del ECM); baja para el número de velocidades y la ubicación de la resistencia.

**(d) Sin confirmar:** número de velocidades; ubicación de la resistencia.

---

## 8. Bocina

**(a) Recorrido**

1. Batería → fusible de **10 A** de la caja del vano (símbolo de bocina en el rótulo) → contacto y bobina del **relé de bocina** (en la placa de relés del vano; el mismo fusible alimenta el relé de bocina de alarma, OM-TA 7-62 y 7-66).
2. **Condición:** siempre (fusible permanente; supuesto razonable, la bocina funciona con el auto apagado en los Kia).
3. Al apretar el **centro del volante** (OM-TA 4-37; 2-3 ítem 2), la bobina del relé encuentra su masa: el contacto de la bocina está en el volante y su cable baja por la **cinta espiral**, que deja girar el volante sin cortar los cables. **Supuesto:** la masa la da el botón (y no el positivo), como en todos los Kia de la época.
4. El relé se cierra y pasa la corriente fuerte a la **bocina**, detrás del parachoques delantero → masa en su soporte.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusible y relé de bocina | `electrical.engine_fuse_box` |
| Botón del volante | no modelado (dentro de `electronics.airbag_driver` / volante) |
| Cinta espiral | `electronics.clock_spring` |
| Columna | `steering.column` |
| Bocina | `electrical.horn` |

**(c) Fuentes y confianza:** OM-TA 7-62, 7-66; OM-TA 4-37. Alta para fusible, relé y botón en el volante; media para la masa por la cinta espiral.

**(d) Sin confirmar:** ubicación exacta de la bocina detrás del parachoques (el modelo la tiene ahí sin fuente TA); si es una sola o dos.

---

## 9. Techo corredizo

**(a) Recorrido**

1. Batería → fusible **S/ROOF 15 A** (permanente) → **motor del techo corredizo** (OM-TA 7-60).
2. Llave en ON → fusible **IGN2 10 A** → segunda entrada del motor, que actúa como «permiso» (OM-TA 7-60 nombra «Sunroof Motor» en ambos fusibles).
3. **Condición:** llave en ON (OM-TA 4-31).
4. La **palanca del techo corredizo**, en la consola del techo junto a las luces de lectura (OM-TA 4-31), manda las órdenes: hacia atrás abre, hacia adelante cierra, hacia arriba inclina; un segundo tope abre o cierra hasta el final solo.
5. **Supuesto:** el motor trae su **propio módulo electrónico** (por eso tiene alimentación permanente más un permiso de ON): cuenta la posición, hace el recorrido automático y el **antipellizco** (si encuentra un obstáculo al cerrar en automático, retrocede, OM-TA 4-32).
6. Motor en el frente del marco → dos cables por los rieles → vidrio. Masa en el marco o en un cable propio.

**(b) Componentes**

| Componente | Id del modelo |
|---|---|
| Fusibles S/ROOF e IGN2 | `electrical.interior_fuse_panel` |
| Palanca en la consola del techo | `lighting.interior_lamps` (hoy va en la misma pieza) |
| Motor, marco, rieles y vidrio | `body.sunroof` |

**(c) Fuentes y confianza:** OM-TA 4-31 a 4-33; OM-TA 7-60; techo de serie en la Sport según CL-2015. Alta para fusibles y condición; media para el módulo dentro del motor (el antipellizco y el recorrido automático lo exigen).

**(d) Sin confirmar:** si el motor tiene módulo propio o lo maneja el módulo de carrocería.

---

## 10. Radio, encendedor y toma de 12 V, tablero de instrumentos

### 10.1 Radio

**(a) Recorrido de la radio original**

1. Batería → fusible **AUDIO 20 A** (permanente): memoria de emisoras y reloj, y la potencia de los parlantes (OM-TA 7-59).
2. Llave en ACC → fusible **ACC 10 A**: señal de encendido de la radio (OM-TA 7-61).
3. Circuito de posición (TAIL) → iluminación de la radio cuando se encienden las luces.
4. Masa por el conector.
5. Mandos del volante: sus cables pasan también por la cinta espiral.

**El auto tiene una Pioneer 2-DIN no original.** Normalmente se conecta con un **adaptador de arnés** al conector original, que entrega: cable amarillo = permanente (AUDIO), rojo = ACC, naranja = iluminación, negro = masa. **Supuesto:** el instalador usó ese adaptador; si se cortaron cables, el recorrido puede ser otro. Los mandos del volante solo funcionan con la Pioneer si se puso una interfaz.

| Componente | Id del modelo |
|---|---|
| Fusibles AUDIO y ACC | `electrical.interior_fuse_panel` |
| Radio Pioneer | `electronics.head_unit` |
| Antena | `electronics.roof_antenna` |
| Mandos del volante (cables por la cinta espiral) | `electronics.clock_spring` |
| Arnés | `electronics.main_wiring_harness` |

### 10.2 Encendedor y toma de 12 V

1. Llave en ACC u ON (OM-TA 4-112) → fusible **C/LIGHT 15 A** → **encendedor** → masa por su vaso metálico.
2. Fusible **P/OUTLET 15 A** → **toma de 12 V** → masa (OM-TA 7-61). Máximo 10 A (OM-TA 4-115). **Supuesto:** también en ACC u ON, como el encendedor; el manual pide usarla con el motor en marcha.
3. **Ubicación:** los dos van en la base de la consola central, delante de la palanca de cambios, uno al lado del otro: encendedor a la izquierda, toma a la derecha (OM-TA 2-3 ítems 15 y 16).
4. **Equipamiento chileno:** CL-2015 dice «**Cenicero y encendedor**: SI». La toma de 12 V adicional («Power outlet*») **no aparece** en la ficha. Confianza alta para el encendedor; la toma, sin confirmar.

| Componente | Id del modelo |
|---|---|
| Fusibles C/LIGHT y P/OUTLET | `electrical.interior_fuse_panel` |
| Encendedor | no modelado |
| Toma de 12 V (si existe) | no modelado |
| Consola central | `body.center_console` |

### 10.3 Tablero de instrumentos

1. Batería → **ROOM1 10 A** (memoria: reloj, cuentakilómetros parcial, computador a bordo, OM-TA 7-59).
2. Llave en ON → **CLUSTER 10 A** (alimentación principal, OM-TA 7-60) y **A/BAG IND 10 A** (testigo del airbag, OM-TA 7-61).
3. Circuito TAIL → iluminación (además exige ON, OM-TA 4-76).
4. Testigos que llegan por cable desde cada circuito: alta (fusible del relé de alta), intermitentes, neblineros, puerta abierta, freno de mano, etc.
5. Masa por el conector.

| Componente | Id del modelo |
|---|---|
| Fusibles ROOM1, CLUSTER, A/BAG IND | `electrical.interior_fuse_panel` |
| Tablero de instrumentos | `electronics.instrument_cluster` |

**(c) Fuentes y confianza de la sección 10:** OM-TA 7-59 a 7-61; OM-TA 4-112, 4-115, 4-76; OM-TA 2-3; CL-2015. Alta para fusibles y condición del encendedor; media para la toma; el arnés de la Pioneer es supuesto.

**(d) Sin confirmar:** si el auto trae toma de 12 V además del encendedor; cómo se conectó la Pioneer.

---

## 11. Módulo de carrocería (BCM o TACM)

**Qué concentra, según lo que el manual dice que hace el auto y lo que la tabla le atribuye** (confianza media: se deduce de los fusibles «BCM/TACM» y del comportamiento):

- Apagado automático de las luces de posición (battery saver) y, si equipa, el escort de faros (sección 1.2).
- Luces diurnas, si equipa (1.8).
- Destellos de balizas al cerrar y abrir y en la alarma, si equipa (1.5, 4).
- Cierre centralizado: recibe control remoto, llave, interruptor y velocidad; maneja los relés de cierre, apertura y portalón (4).
- Luces interiores: los 30 segundos, el apagado gradual y el de 20 minutos (2).
- Los 30 segundos de alzavidrios después de sacar la llave (3, supuesto).
- Avisos sonoros: llave puesta con puerta abierta, luces encendidas, cinturón (la tabla nombra «Seat Belt Timer», «Ignition Key ILL. & Door Warning Switch»).
- **Probablemente** la intermitencia del limpiaparabrisas y el temporizador del desempañador (supuesto).

**Qué no hace** (confianza media-alta):

- **No es la unidad de destellos**: es una pieza aparte (sección 1.5).
- **No enciende los faros directamente**: los faros van por relés en el vano (1.1). Que pase o no la orden de la palanca, sin confirmar.
- **No maneja la luz de freno** (interruptor del pedal directo), **ni el retroceso** (interruptor de la caja directo), **ni la bocina normal** (botón del volante al relé).
- **No maneja el A/C** (lo decide el computador del motor) **ni el ventilador** (perilla y resistencia).
- **No maneja el techo corredizo** (supuesto: tiene módulo propio).
- **No es el inmovilizador** ni el computador del motor.

**Dónde va físicamente: sin fuente TA.** No se encontró figura ni texto que lo ubique. Lo habitual en Hyundai y Kia de esa época, **supuesto**: atornillado detrás del panel bajo del tablero del lado del conductor, junto a la caja de fusibles interior o pegado a ella. Hoy el modelo lo tiene ahí (`electronics.bcm`: «detrás del tablero, lado conductor, junto al panel de fusibles interior»), lo que es coherente pero no está confirmado. Las ventas de repuestos usados del TA confirman que es una pieza aparte con número 95400-1Y…, pero no dicen dónde va (no se citan porque no se pudieron leer completas).

**BCM o TACM:** el manual escribe «BCM/TACM». La EX Sport chilena trae control remoto («Keyless») y cierre centralizado, lo que puede hacer cualquiera de los dos. **Sin confirmar** cuál trae.

| Componente | Id del modelo |
|---|---|
| Módulo de carrocería | `electronics.bcm` |
| Fusibles que lo alimentan (ROOM1, ACC, CLUSTER, IGN2, IG1_2, IG2_2, DRL) | `electrical.interior_fuse_panel` |

---

## Piezas que faltan en el modelo y convendría agregar

Propuesta para una fase posterior (esta fase no toca `research/parts.json` ni el modelo). Las ubicaciones con fuente vienen del manual TA; las demás van marcadas como supuesto.

| Id propuesto | Pieza | Dónde va en el auto | Fuente de la ubicación | Confianza de la ubicación |
|---|---|---|---|---|
| `electronics.light_switch_lever` | Palanca de luces, intermitentes y neblineros | A la izquierda de la columna de dirección, bajo el volante | [OM-TA 2-3, ítem 4](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf) | alta |
| `electronics.wiper_switch_lever` | Palanca del limpiaparabrisas y lavaparabrisas (con la perilla del trasero en la punta) | A la derecha de la columna de dirección | [OM-TA 2-3, ítem 5; 4-86](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf) | alta |
| `electronics.hazard_switch` | Interruptor de balizas | Arriba al centro del tablero, sobre la radio, entre las salidas de aire centrales | [OM-TA 2-3, ítem 7](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf) | alta |
| `electrical.flasher_unit` | Unidad de destellos y relé de balizas | **Supuesto:** en la caja de fusibles interior o detrás del interruptor de balizas | Existencia: [OM-TA 7-60 (fusible HAZARD)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf); ubicación sin fuente | baja |
| `body.power_window_master_switch` | Botonera del conductor (cuatro alzavidrios y bloqueo) | Apoyabrazos de la puerta delantera izquierda | [OM-TA 2-2, ítems 3 y 4](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf) | alta |
| `body.door_switch_panel_driver` (o subpiezas de la anterior) | Mando de espejos, botón de abatimiento e interruptor de cierre centralizado | Puerta del conductor, delante de la botonera, bajo la manilla interior | [OM-TA 2-2, ítems 2, 5 y 6](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf) | alta |
| `body.power_window_switch_passenger` (×3 o una pieza) | Interruptores del copiloto y traseros | En el tapiz de cada puerta | [OM-TA 4-21](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf) | media (el punto exacto en cada tapiz es estimado) |
| `electrical.cigarette_lighter` | Encendedor (y toma de 12 V si existe) | Base de la consola central, delante de la palanca de cambios; encendedor a la izquierda, toma a la derecha | [OM-TA 2-3, ítems 15 y 16](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf); encendedor confirmado en [CL-2015](http://web.archive.org/web/20151231100634/http://www.kia.cl:80/modelo/download/0003500012/Morning-ficha-t%C3%A9cnica.pdf) | alta |
| `hvac.blower_resistor` | Resistencia de velocidades del ventilador | **Supuesto:** en la caja del ventilador, bajo el tablero del lado del copiloto, junto al motor | Existencia: [OM-TA 7-59 (fusible BLOWER: «Blower Resistor»)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf); ubicación sin fuente | baja |
| `body.washer_pump_front`, `body.washer_pump_rear` | Bombas del lavaparabrisas | Abajo en el depósito, esquina delantera derecha del vano, detrás del parachoques | Depósito: [OM-TA 2-4 ítem 7](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf); dos bombas: [Japoto Parts](https://japotoparts.com/en/part/kia/picanto/windscreen+washer+pump/20987536) | media para el lugar, baja para que sean dos |
| `body.wiper_motor_rear` | Motor del limpiaparabrisas trasero | Dentro del portalón, bajo el eje de la plumilla, abajo al centro del vidrio | Eje de la plumilla: [research/ta.md](ta.md) §5 (foto); motor detrás: supuesto | media |
| `body.tailgate_lock_actuator` | Motor y chapa del portalón (con el interruptor de la luz del maletero) | Borde inferior del portalón, al centro | Supuesto (posición habitual; [OM-TA 4-19](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf) confirma que el portalón se traba con las puertas en el tipo B) | baja |
| `lighting.luggage_lamp` | Luz del maletero (separarla de `lighting.interior_lamps`) | Costado del maletero (el modelo hoy la pone a la izquierda) | Existencia: [OM-TA 4-89](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf); lado sin fuente | baja para el lado |
| `electronics.rke_receiver` | Receptor del control remoto | **Supuesto:** dentro del módulo de carrocería. Agregarlo solo si se confirma que es una pieza aparte | Sin fuente | baja |

**Mejor como partes internas que como piezas nuevas** (cumplen la idea de «una pieza por objeto físico» sin agregar cajitas sin ubicación cierta):

- En `electrical.engine_fuse_box`: relés de luz alta, luz baja, bocina, bocina de alarma (si existe), ventilador del habitáculo, A/C y desempañador; fusibles grandes de 40 y 50 A hacia la caja interior. Fuente: [OM-TA 7-62, 7-65 y 7-66](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf). Confianza alta para la lista.
- En `electrical.interior_fuse_panel`: relés de luces de posición y de alzavidrios (confirmados dentro, [OM-TA 7-65](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150625053608182_91DFJXM5.pdf)); relés de cierre, apertura, portalón, neblineros y luz interior, y unidad de destellos (supuesto que van dentro); fusible de memoria ROOM1.

**Correcciones sugeridas a las fichas** (para la fase de datos, no aplicadas):

- `data/knowledge/body.json`, paso «Los vidrios suben y bajan»: además del fusible, pasa por el **relé de alzavidrios** de la caja interior y por la **botonera del conductor**; funcionan solo en ON y unos 30 s después.
- `data/knowledge/lighting.json`, paso «Pides luz con la palanca»: el manual TA no confirma que la orden de los faros pase por el módulo; lo que sí pasa por el módulo son las luces de posición (battery saver).
- `data/knowledge/electronics.json`, ficha `electronics.bcm`: la unidad de destellos es aparte; la alarma no consta en la versión chilena; la ubicación es un supuesto.
- `electrical.interior_fuse_panel`: ya dice «trae un fusible de memoria»; el manual TA lo confirma (ROOM1).

## Pendientes generales (mirar en el auto)

1. Rótulo de la tapa de la caja interior: confirma qué fusibles hay en la versión chilena.
2. Tecla del alzavidrios del conductor: ¿dice AUTO? ¿sube sola?
3. Palanca de luces: ¿tiene segundo anillo de neblinero trasero?
4. Puerta del conductor: ¿hay interruptor de cierre centralizado (dos teclas, candado cerrado y abierto)?
5. ¿Hay etiqueta «SECURITY SYSTEM» (alarma)?
6. Consola delante de la palanca: ¿solo encendedor, o encendedor y toma?
7. Techo: ¿hay luz de techo separada de la consola del techo?
8. Portalón: ¿tiene chapa de llave (tipo A) o no (tipo B)?

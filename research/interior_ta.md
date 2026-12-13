# Interior del Kia Morning TA facelift (EX 1.2L 5MT SPORT, Chile): qué es de verdad

Investigación del 2026-12-13 para corregir `model/parts/interior.py` y `layout.INTERIOR`. Mismo sistema de coordenadas que [research/ta.md](ta.md): x hacia atrás desde el parachoques, y desde el costado izquierdo (conductor), z desde el suelo; «izquierda» y «derecha» son las del auto.

## Fuentes

| Sigla | Fuente | Qué aporta |
|---|---|---|
| **CL-2015** | [Ficha técnica Kia Chile, Morning, diciembre 2015 (Internet Archive)](http://web.archive.org/web/20151231100634/http://www.kia.cl:80/modelo/download/0003500012/Morning-ficha-t%C3%A9cnica.pdf) | Equipamiento de la columna «EX 1.2L 5MT SPORT». Es solo texto: no trae fotos del interior |
| **CL-2016** | [Ficha técnica Kia Chile, Morning, enero y abril 2016 (Internet Archive)](http://web.archive.org/web/20161119180547/http://www.kia.cl:80/modelo/download/0003500012/Morning-Ficha-T%C3%A9cnica.pdf) | Ídem; repite las mismas líneas de interior |
| **OM-2** | [Manual del propietario Kia Morning TA, Europa 2016, cap. 2 «Your vehicle at a glance» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023454368_32K3Q22L.pdf) | Figuras OTA010001L (vista interior con la puerta del conductor) y OTA010002 (tablero completo) |
| **OM-3** | [Manual TA, cap. 3 «Safety features» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023602368_XR5C956G.pdf) | Asientos (OTA032001L), apoyacabezas, bolsillo del respaldo, bandeja bajo el asiento, abatimiento trasero |
| **OM-4** | [Manual TA, cap. 4 «Features of your vehicle» (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023756558_B6XBRSGE.pdf) | Alzavidrios (4-21 a 4-25), techo corredizo (4-31), espejo interior (4-38), luces interiores (4-87 a 4-89), guantera, portavasos, encendedor, toma de 12 V, viseras, cubrepisos (4-110 a 4-118) |
| **OM-AV** | [Manual TA, capítulo de audio (PDF)](https://ownersmanual.kia.com/full_webhelp/TA/2016/en_GB/manual/20150204023902277_R9D1H2AF.pdf) | Puerto AUX/USB/iPod, control de fader (delantero/trasero) |
| **CAT-PE** | [Catálogo Kia Picanto TA PE (facelift), Líbano, 2015 (PDF)](https://www.kia.com/content/dam/kwcms/lb/en/pdf/TA-PE-GE-LHD-low.pdf) | Fotos oficiales del interior facelift con volante a la izquierda, paquetes de tapiz, guarda objetos, abatimiento 60:40 |
| **GOAUTO** | [GoAuto, reseña de la gama Kia Picanto 2016 (Australia, TA facelift)](https://goauto.com.au/car-reviews/kia/picanto/range/2016-04-18/34195.html) | Cuatro parlantes, rejillas de parlante arriba del tablero, portavasos, sin bolsillos en las puertas traseras |
| **KM77-15** | [km77, KIA Picanto (2015), impresiones del interior](https://www.km77.com/coches/kia/picanto/2015/5-puertas/informacion/kia-picanto-2015-impresiones-del-interior) | Mercado español, TA facelift: portavasos, 12 V y USB/AUX en la consola, plafón único, doble fondo del maletero |
| **KM77-11** | [km77, KIA Picanto (2011), impresiones del interior](https://www.km77.com/coches/kia/picanto/2011/5-puertas/informacion/kia-picanto-2011-impresiones-del-interior) | TA antes del facelift: guantera, bolsillos de puerta con botella, bandeja del maletero, sin rueda de repuesto en España |
| Fotos | `research/ref_ta/interior_*.jpg` (Wikimedia Commons; autor y licencia en [research/ref_ta/README.md](ref_ta/README.md)) | Tablero, radio, aire acondicionado, paquete de color |

Confianza: **alta** = ficha chilena o manual TA; **media** = catálogo o fotos oficiales del TA facelift de otro mercado, o una reseña del TA; **baja** = inferencia o fuente que no es de la versión chilena. Las figuras del manual y del catálogo se miraron como referencia local (no entran al repositorio). Las medidas en metros que aparecen abajo son **estimaciones** hechas sobre esas figuras, salvo que se diga otra cosa.

Ojo con el JA: varias búsquedas de «Morning 2017» o «Picanto features» devuelven páginas del JA (por ejemplo, la página de características de kia.com Líbano es del Picanto JA 2022). No se usaron.

---

## 1. Alzavidrios traseros

**Respuesta:** eléctricos en las cuatro puertas. Cada puerta trasera trae su propio botón en el tapiz (no manivela). El conductor tiene cuatro botones más el botón de bloqueo de los alzavidrios de los pasajeros, en el panel de su puerta, y su ventana tiene bajada automática de un toque.

**Evidencia:**
- CL-2015 y CL-2016, columna EX 1.2L 5MT SPORT: «Alzavidrios eléctricos totales: SI». Confianza **alta**.
- OM-4 págs. 4-21 y 4-22 (figura OTA040012): botón del conductor (1), del copiloto (2), traseros izquierdo (3) y derecho (4) en el panel del conductor; bloqueo (7); un botón en cada puerta trasera, sobre el apoyabrazos. El manual también trae «Manual windows (if equipped)» con manivela (4-25), que corresponde a versiones sin alzavidrios eléctricos. **Alta** para la Sport (por la ficha).
- La subida automática del conductor y el antiatrapamiento son «if equipped» (OM-4; CAT-PE punto 6 «Safety driver's-side power window», opcional). Para la Sport chilena: **sin confirmar**. La bajada automática del conductor aparece en la figura (tecla «AUTO DOWN»): **media**.

## 2. Respaldo trasero 60/40: de qué lado queda la parte ancha

**Respuesta:** probablemente la parte **angosta (40) a la izquierda**, detrás del conductor, y la **ancha (60) a la derecha**. No está confirmado.

**Evidencia:** CL-2015 confirma «Asientos traseros abatibles 60/40» (**alta** para la existencia). La única imagen que muestra el lado es la foto «60:40 split-folding rear seats» de CAT-PE (catálogo del facelift con volante a la izquierda, foto tomada desde el maletero hacia adelante): queda en pie el respaldo de la izquierda, que se ve más angosto, y está abatido el de la derecha, más ancho. La foto es pequeña (225 × 150 px en el PDF) y la perspectiva engaña, así que la confianza es **baja**. Ni el manual ni las reseñas dicen el lado. Mirar en el auto.

Otros datos: el respaldo se libera con un botón en la parte de arriba, junto al hombro de cada sección (OM-3 figura OTA032001L, ítem 12). El manual describe también el abatimiento de cojín y respaldo (el cojín se levanta y se lleva hacia adelante, tipos A y B; OM-3 págs. 3-13 y 3-14). El catálogo dice que queda plano («2nd row full-folding»). Si el auto chileno trae cojín abatible: **sin confirmar**.

## 3. Apoyacabezas traseros

**Respuesta:** **dos o tres; sin confirmar para Chile.** Son apoyacabezas separados, con dos varillas, regulables en altura y desmontables con botón de liberación.

**Evidencia:**
- OM-3 figura OTA032001L (vista de arriba): dibuja **dos** apoyacabezas traseros (ítem 11, «if equipped»), en las plazas laterales. Págs. 3-11 y 3-12: se suben tirando, se bajan con el botón de la guía y se sacan con ese botón. **Alta** para el tipo.
- CAT-PE, foto lateral del habitáculo («Room to stretch»): un auto con **tres** apoyacabezas traseros. KM77-15 y KM77-11 (España): tres plazas con apoyacabezas regulables. **Media** para que existan versiones con tres.
- La ficha chilena no lo dice. Como el modelo tiene dos y el manual dibuja dos, dejar dos hasta mirar el auto (**baja**).

## 4. Parlantes

**Respuesta:** probablemente **cuatro**: dos rejillas redondas arriba del tablero, en las esquinas junto a los parantes del parabrisas, y dos parlantes más (lo más probable, en las puertas delanteras abajo adelante). Si hay parlantes en las puertas traseras: sin confirmar. No hay parlantes en la bandeja del maletero en ninguna fuente.

**Evidencia:**
- Rejillas redondas en ambos extremos de la cara superior del tablero: se ven en OM-2 figura OTA010002 y en `interior_tablero_completo_prefacelift_2013.jpg` (a la derecha, junto al parante). GOAUTO las llama «dash-top speaker grilles». **Media-alta** para su posición.
- Cantidad: GOAUTO dice cuatro parlantes en el Picanto 2016 australiano (TA facelift, versión base). CAT-PE ofrece un audio «3.0» de seis parlantes como opción. La radio del TA tiene control de fader adelante/atrás (OM-AV), lo que sugiere parlantes traseros en al menos una configuración. **Baja** para la Sport chilena (la ficha solo dice «Radio CD-MP3-AUX-USB y iPOD», Bluetooth y mandos al volante). Además, el auto tiene hoy una radio Pioneer no original ([research/ta.md](ta.md) §3), que pudo cambiar los parlantes.
- Parlante en la puerta delantera, abajo adelante: es la posición del modelo actual y la habitual en Kia, pero **no la vi en ninguna fuente del TA** (las fotos del catálogo cortan esa zona). **Baja**.

## 5. Consola central

**Respuesta:**
- **Portavasos:** **dos, lado a lado**, en la parte de adelante de la consola, **delante de la palanca de cambios** y detrás del panel de enchufes. Son de tipo escamoteable: se aprieta un botón y aparecen dos mitades giratorias que sujetan las latas; plegadas dejan un hueco para objetos. **Alta** (OM-4 4-113 y 4-114, figuras OTA040087 y OTA040094; CAT-PE punto 3 «Rotating dual cup holder... in the floor console»; CL-2015 «Posa vasos delantero: SI»).
- **Enchufes:** en la cara frontal de la consola, bajo el panel del aire, dos tomas: el **encendedor** (con cenicero que se pone en un portavasos) a la izquierda y la **toma de 12 V** con tapa a la derecha (OM-2 ítems 16 y 15; OM-4 4-112 y 4-115). CL-2015: «Cenicero y encendedor: SI». **Alta**.
- **AUX / iPod / USB:** una placa con la entrada AUX (3,5 mm) y el USB en esa misma zona, entre las tomas, encima de los portavasos (OM-AV «Aux, USB and iPod port»; KM77-15 «junto a la toma de 12 V»; foto de Commons [Kia Picanto car in Israel, January 2024 24](https://commons.wikimedia.org/wiki/File:Kia_Picanto_car_in_Israel,_January_2024_24.jpg), no descargada, que muestra la placa rotulada «AUX iPod USB»). CL-2015: «Radio AUX - USB: SI». **Alta** para que exista; **media** para la posición exacta.
- **Apoyabrazos central:** **no hay**. Ninguna figura del manual ni foto lo muestra; el manual no lo nombra. **Media-alta**.
- **Palanca de cambios (manual):** sale de la consola con un fuelle de cuero (CL-2015: «Volante y palanca de cambio de cuero»), con un marco plateado en el catálogo. Detrás de ella, un hueco ovalado pequeño (OM-2 figura OTA010002, entre la palanca y el freno de mano).
- **Freno de mano:** palanca central de tirar, en la parte trasera de la consola (OM-2 ítem 14). Al final de la consola hay un portabotellas para los de atrás (KM77-15; en la figura del manual, la zona del ítem 17, que en Europa lleva los botones de la calefacción de asientos). **Alta** para el freno; **media** para el portabotellas.

Orden de adelante hacia atrás, con medidas estimadas sobre OM-2 OTA010002 y el catálogo: panel de enchufes vertical (x ≈ 1,38–1,43) → portavasos dobles Ø ≈ 0,075 m, centros en y ≈ CY ± 0,045 (x ≈ 1,44–1,53) → palanca de cambios (x ≈ 1,55–1,68) → hueco ovalado (x ≈ 1,69–1,75) → freno de mano (x ≈ 1,77–2,02) → portabotellas trasero (x ≈ 2,03–2,09).

## 6. Techo

**Respuesta:**
- **Consola de techo delantera**, al centro, justo detrás del borde superior del parabrisas y delante del techo corredizo: **dos luces de lectura** (una por lado, se encienden apretando el lente), un interruptor de tres posiciones (puerta, apagado, encendido) y, entre las luces, la **palanca del techo corredizo** (adelante y atrás para deslizar, hacia arriba para inclinar). **Alta** (OM-4 4-31, figura OTA040022, y 4-87, figura OTA040058: «sunroof control lever located on the overhead console»).
- **Luz de techo** (plafón): es una luz aparte, rectangular, con su propio interruptor (OM-4 4-88, figura OTA040181; «if equipped»). Con techo corredizo, lo más probable es que vaya **detrás del vidrio**, al centro del techo. **Baja** para la posición: ninguna fuente lo muestra. KM77 dice que su auto (sin techo corredizo) tenía un solo plafón adelante.
- **Manillas de techo:** el catálogo (foto lateral del habitáculo) muestra **una manilla sobre la puerta trasera derecha**; lo habitual en Kia es una sobre cada puerta de pasajero (tres) y **ninguna sobre el conductor**. **Baja-media**. El «porta anteojos» que confirma CL-2015 suele ir en ese lugar sobre la puerta del conductor, pero no encontré figura del TA (la del manual, OSA0470221, es de otro modelo). **Baja**.
- **Viseras:** traen espejo con tapa corredera (CL-2015 «Parasol con espejo: SI»; OM-4 4-114). GOAUTO dice que ambas viseras traen espejo; la luz del espejo es «if equipped» (OM-4 4-115) y el catálogo la pone solo en la del conductor. Se sueltan del gancho central para girarlas hacia la ventana lateral. **Alta** para el espejo; **baja** para la luz y para que ambas lo traigan en Chile.

## 7. Tablero

Fuentes: OM-2 figura OTA010002 (dibujo de frente), CAT-PE (foto de frente del tablero facelift), `interior_tablero_completo_prefacelift_2013.jpg`, `interior_tablero_lado_copiloto.jpg`, `interior_consola_aire_manual.jpg`, `interior_radio_original.jpg`. **Alta** para la forma general (se repite igual en todas); las medidas son **estimaciones**, con la escala fijada por la distancia entre las dos rejillas centrales (0,315 m en el modelo actual).

- **Instrumentos:** tres esferas cilíndricas (velocímetro grande al centro) bajo una **visera propia** que sobresale del tablero frente al conductor (CAT-PE «Supervision cluster: three cylindrical housings»).
- **Botón de emergencia:** en una **cápsula sobre la cara superior del tablero, al centro**, encima de la radio, más cerca del parabrisas que de la radio (≈ 0,07 × 0,015 m). No va en la consola.
- **Rejillas centrales:** dos, **verticales y trapezoidales**, a cada lado de la radio (≈ 0,06 m de ancho × 0,095 m de alto), con lamas horizontales. Están bien en el modelo (cajas en y ≈ 0,64 y 0,95), salvo la altura.
- **Radio:** arriba en la columna central, entre las rejillas (≈ 0,22 × 0,085 m), con la ranura del CD arriba y dos perillas redondas en los costados.
- **Panel del aire acondicionado manual:** justo debajo de la radio, en un marco con forma de rombo alargado de bordes redondeados (≈ 0,21 × 0,08 m), con **tres perillas redondas** con anillo plateado (Ø ≈ 0,055 m: modo, ventilador 0–4, temperatura), y debajo una fila con el botón A/C, el testigo del airbag del copiloto y el desempañador trasero.
- **Franja decorativa plateada:** nace en el costado izquierdo de la columna central, baja envolviendo por debajo el panel del aire y sigue hacia la derecha, subiendo apenas, hasta abajo de la rejilla lateral derecha; separa la parte alta del tablero de la guantera. En el puesto del conductor hay un trazo corto bajo la rejilla lateral izquierda. En el paquete rojo del catálogo («Special package black») esa franja es **negra brillante**; en `interior_tablero_paquete_color.jpg` es del color del paquete. Qué color lleva la Sport chilena: **sin confirmar**.
- **Rejillas laterales:** en ambos extremos del tablero, **rectangulares con esquinas redondeadas y lamas horizontales** (≈ 0,10 × 0,055 m), no redondas.
- **Rejillas de parlante:** redondas, sobre la cara superior del tablero en ambos extremos, junto a la base del parante del parabrisas (§4).
- **Airbag del copiloto:** en la cara superior, al lado derecho, con la marca «AIRBAG» cerca de la rejilla lateral derecha.
- **Guantera:** abajo a la derecha, bajo la franja plateada, con la manilla arriba al centro de la tapa; iluminada (CL-2015 «Guantera iluminada»; CAT-PE: 9,6 L). Abre sola al tirar la manilla (OM-4 4-110).
- **Tapa de fusibles:** abajo a la izquierda, en la cara del tablero junto a la puerta, bajo la columna de la dirección, con rótulo «FUSE BOX» (OM-2 ítem 16 de OTA010001L y la tapa de OTA010002). El modelo ya tiene esa abertura.
- **Bajo la rejilla lateral izquierda:** un panel de botones (regulación de altura de los focos y otros «if equipped»; OM-2 OTA010001L ítems 11–15).
- **Bandejas:** no hay bandeja abierta en el tablero. El catálogo nombra una **bandeja bajo el asiento del copiloto** («Under-seat storage tray», OM-3 3-10, «if equipped»; sin confirmar en Chile).

## 8. Tapices de puerta

**Delantera** (OM-2 OTA010001L; CAT-PE, puertas en la foto del tablero; `interior_tablero_paquete_color.jpg`). **Alta** para el orden; las posiciones son estimadas.
- **Manilla interior:** cromada, de palanca, en un rebaje oscuro **arriba y adelante**, cerca de la línea de la ventana (≈ 20–25 % del largo de la puerta desde adelante).
- **Seguro:** botón de bloqueo/desbloqueo **junto a la manilla** (OM-2 ítem 1, «Door lock/unlock button», 4-16). En el conductor, el botón del cierre centralizado va en el panel de los alzavidrios (ítem 2).
- **Botones:** un panel inclinado que baja desde la manilla hacia atrás y se une al apoyabrazos. En el conductor, de arriba abajo: botón para plegar los espejos y mando de los espejos, y abajo los cuatro botones de alzavidrios y el de bloqueo. En el copiloto, un solo botón.
- **Apoyabrazos:** horizontal, bajo el panel de botones, con un tirador hundido para cerrar la puerta.
- **Bolsillo:** abajo, a lo largo de la puerta, con un **portabotellas en su extremo delantero** (CAT-PE punto 2 «Door map pocket with bottle holder»; KM77-11: cabe una botella de 1 L).
- **Parlante:** ver §4 (no confirmado).
- Tapiz del paquete rojo del catálogo: inserto **rojo** en la franja del apoyabrazos («red door trim»).

**Trasera** (OM-4 OTA040012, ítems 3 y 4; GOAUTO). **Media**.
- Botón del alzavidrios en el apoyabrazos, en su parte delantera. Manilla interior adelante y arriba, como en la delantera.
- **Sin bolsillo** (GOAUTO: «no rear door pockets»). Parlante: sin confirmar.

## 9. Asientos y tapiz «interior deportivo rojo»

**Respuesta:**
- CL-2015 solo dice «Interior deportivo rojo» (exclusivo de la Sport), «Pedales en aluminio» y «Volante y palanca de cambio de cuero». No describe el dibujo. **Alta** para eso.
- El paquete de Kia que coincide es el **«Special package black»** de CAT-PE (opción de la versión EX del facelift): **centro del cojín y del respaldo en tela tricot roja**, **costados y laterales en cuero sintético y PVC**, con los refuerzos laterales (bolsters) en **gris claro** y la parte de atrás y los costados exteriores en **negro**; tapiz de puerta rojo y franja del tablero negra. Que el chileno sea ese mismo paquete es una **inferencia (media-baja)**: no hay foto oficial chilena. La foto de Commons `interior_tablero_paquete_color.jpg` muestra otro paquete de color (anaranjado-rojo con franja del tablero del mismo color).
- **Apoyacabezas delantero:** separado, con dos varillas, regulable en altura y desmontable (OM-3 3-7 a 3-9). **Alta**. En la foto del paquete rojo es negro.
- **Regulaciones:** palanca de deslizamiento bajo el borde delantero del cojín, perilla o palanca del respaldo al costado exterior trasero, y **palanca de altura del cojín solo en el asiento del conductor**, al costado exterior (OM-3 3-2 y 3-5, «if equipped»). La ficha chilena no lo dice: **media-baja** para la Sport.
- **Bolsillo en el respaldo:** en los respaldos del conductor y del copiloto (OM-3 3-10; CL-2015 «Bandejas tras asientos de conductor y copiloto: SI», que interpreto como esos bolsillos). **Media-alta**.
- Respaldo trasero: mismo dibujo que adelante en el catálogo (centro de tela, costados de otro material). Para Chile, **sin confirmar**.

## 10. Piso y maletero

- **Cubrepisos:** el manual describe anclajes para el cubrepiso del conductor («if equipped», OM-4 4-118). La ficha chilena **no** menciona cubrepisos. Si los originales son de goma o alfombra: **sin confirmar**.
- **Bandeja del maletero:** sí, «Cubre equipaje: SI» (CL-2015, **alta**). Es una bandeja que cubre el maletero detrás del respaldo trasero, bajo el vidrio (CAT-PE «rear package tray»).
- **Piso del maletero:** piso con **doble fondo**: bajo la tapa hay una caja de plástico con compartimentos («Luggage under-floor box», CAT-PE punto 6; KM77-11 y KM77-15). **Media**.
- **Rueda de repuesto:** el manual contempla rueda temporal T105/70 D14 o kit de reparación (TMK) «si equipa» ([research/ta.md](ta.md) §2); en España venía solo el kit bajo el doble fondo (KM77). En Chile: **sin confirmar**. Luz del maletero a la izquierda (KM77-15; CAT-PE punto 10).

## 11. Espejo retrovisor interior

**Respuesta:** día y noche **manual**, con palanca abajo al centro (se tira hacia uno para la posición noche; OM-4 4-38, figura OTA040028L). **Alta**. Va **pegado arriba del parabrisas**, en la franja negra, justo delante de la consola de techo; no cuelga del forro del techo. **Media**: en `interior_tablero_completo_prefacelift_2013.jpg` el brazo sube hasta el borde superior del vidrio; la figura del manual lo muestra junto a la consola de techo sin que se vea con claridad el pie.

---

## Correcciones al modelo

Prioridad según cuánto se nota y cuán seguro es el dato. Las medidas son estimaciones para empezar, no datos; revisar con renders.

1. **Consola central (`_console`, `INTERIOR["console"]`)** — confianza alta.
   - Agregar un **panel frontal vertical** bajo el panel del aire (x ≈ 1,38–1,43, z ≈ 0,45–0,58) con dos tomas redondas (Ø ≈ 0,028 m, en y ≈ CY ∓ 0,045: encendedor a la izquierda, 12 V con tapa a la derecha) y una placa AUX/USB entre ellas (≈ 0,06 × 0,02 m).
   - Agregar **dos portavasos lado a lado** delante de la palanca: rebajes Ø ≈ 0,075 m, profundidad ≈ 0,06, centros en (x ≈ 1,485, y ≈ CY ± 0,045). Nueva clave `cup_holders` en `layout.INTERIOR["console"]`.
   - **Correr la palanca de cambios hacia atrás:** `shifter.x` de (1,44, 1,61) a ≈ (1,55, 1,68); agregar un fuelle de cuero (cono negro) sobre la abertura.
   - El freno de mano: dejar la ranura (`brake_slot`) en ≈ (1,77, 2,02) y agregar la palanca. Al final, un portabotellas (Ø ≈ 0,07) en x ≈ 2,06. Sin apoyabrazos.
2. **Tablero (`_dashboard`, `INTERIOR["dash"]`)** — confianza alta.
   - **Rejillas laterales rectangulares:** cambiar los cilindros `side_vent` por cajas redondeadas ≈ 0,10 (y) × 0,055 (z) con lamas, en la cara del tablero en y ≈ 0,205 y W − 0,205.
   - **Botón de emergencia:** cápsula sobre la cara superior al centro (y = CY, x ≈ 1,33–1,36, ≈ 0,07 × 0,03 × 0,015).
   - **Rejillas de parlante:** discos Ø ≈ 0,07 sobre la cara superior en ambos extremos, en x ≈ 1,20–1,25 y y ≈ 0,22 y W − 0,22 (junto al parante).
   - **Panel del aire:** bajo la radio, marco romboidal ≈ 0,21 × 0,08 con tres perillas Ø ≈ 0,055 en y ≈ CY − 0,075, CY, CY + 0,075. Revisar que `stack.z` (0,77) deje la radio arriba (centro z ≈ 0,90) y el panel del aire abajo (centro z ≈ 0,79).
   - **Rejillas centrales:** subir y acortar `center_vent` a ≈ 0,06 × 0,095, centradas a la altura de la radio.
   - **Franja decorativa:** una tira (≈ 0,02 m de alto) que envuelve por abajo el panel del aire y corre hacia la derecha hasta bajo la rejilla lateral derecha. Material gris plateado, con nota de que en el paquete rojo podría ser negra o roja.
   - **Instrumentos:** tres cilindros bajo la visera (si se quiere más detalle; hoy es un hueco).
3. **Consola de techo y luces (`_headliner`, `INTERIOR["headliner"]`)** — confianza alta para la consola; baja para el plafón.
   - **Consola de techo** al centro, entre el parabrisas y el borde delantero del techo corredizo (x ≈ 1,62–1,74, ancho ≈ 0,26, alto ≈ 0,03), con dos lentes cuadrados (≈ 0,07) en y ≈ CY ± 0,08 y la palanca del techo al centro. Hoy el hueco del forro en `cx < 1,72, dy < 0,09` queda sin tapar.
   - **Plafón** rectangular (≈ 0,14 × 0,07) detrás del techo corredizo, al centro (x ≈ 2,33–2,40): supuesto.
   - **Espejos de las viseras:** agregar el espejo con tapa en ambas viseras (en la cara que mira hacia abajo cuando está bajada).
   - **Manillas de techo:** tres (sobre el copiloto y ambas puertas traseras) junto al borde del forro; supuesto.
4. **Asientos (`_seat_front`, `_seat_rear`)** — confianza media.
   - Delantero: dividir el tapiz en centro rojo (cojín y respaldo; ya está con `cushion_insert` y `backrest_insert`), **refuerzos laterales gris claro** y costados y espalda negros.
   - Agregar el **bolsillo** en la espalda de ambos respaldos delanteros (≈ 0,30 × 0,20, abajo).
   - Agregar la **palanca de altura** al costado exterior del cojín del conductor (supuesto).
   - Trasero: cambiar `INTERIOR["seat_rear"]["split"]` para que la parte ancha quede a la **derecha** (hoy `backrest_wide` va desde `ya`, a la izquierda), solo después de confirmarlo en el auto. Mantener dos apoyacabezas.
5. **Tapices de puerta (`_door_trim`)** — confianza media.
   - Delantera: subir y adelantar el panel de botones para que baje en diagonal desde la manilla hasta el apoyabrazos; en el conductor, agregar el mando de los espejos y el botón de plegado sobre los cuatro botones. Agregar el portabotellas en el extremo delantero del bolsillo.
   - Tapiz rojo: inserto rojo en la franja del apoyabrazos (paquete del catálogo; supuesto para Chile).
   - Trasera: correcto que no tenga bolsillo.
6. **Maletero** — confianza alta para la bandeja.
   - Agregar la **bandeja del maletero** (`body.package_tray`, placa ≈ 0,01 m de espesor, desde el respaldo trasero hasta el portalón, a la altura de la línea de cintura) y el **doble fondo**. Son piezas nuevas: van en `research/parts.json`, en el módulo y en `data/knowledge/` según [AGENTS.md](../AGENTS.md).
7. **Espejo interior (`_mirror`)** — confianza media. Verificar que el pie quede sobre el vidrio del parabrisas (franja superior) y no sobre el forro; la palanca día/noche ya está.

## Sin confirmar (mirar en el auto)

- Lado de la parte ancha del respaldo trasero 60/40 (la evidencia del catálogo apunta a la derecha, confianza baja) y si el cojín trasero también se abate.
- Dos o tres apoyacabezas traseros.
- Cantidad y ubicación de los parlantes (y si la radio Pioneer cambió algo): ¿hay parlante en las puertas delanteras abajo? ¿en las traseras?
- Dibujo y colores exactos del «interior deportivo rojo» chileno, y color de la franja del tablero.
- Posición del plafón con techo corredizo; manillas de techo; lugar del porta anteojos.
- Palanca de altura del asiento del conductor; bandeja bajo el asiento del copiloto; luz del espejo de la visera.
- Subida automática y antiatrapamiento del alzavidrios del conductor.
- Cubrepisos originales (goma o alfombra) y si trae rueda temporal o kit de reparación.
- Si el pie del espejo interior va pegado al vidrio (probable) o al techo.

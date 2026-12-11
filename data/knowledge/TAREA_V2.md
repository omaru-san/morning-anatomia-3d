# Tarea: agregar la versión 2 (lenguaje directo) a los archivos de conocimiento

Auto: Kia Morning/Picanto TA facelift 2017, motor Kappa 1.25 MPI (G4LA) a bencina, caja manual de 5 con embrague de cable, dirección eléctrica, freno de disco adelante y tambor atrás, ABS sin control de estabilidad, aire acondicionado manual, llave física (sin botón de encendido), 2 airbags, techo corredizo.

Lee `data/knowledge/README.md` completo; la sección "Versión 2" es tu contrato. Luego, para cada sistema que te asignaron, abre `data/knowledge/<sistema>.json` y agrega el bloque `simple` en la raíz y en CADA pieza. No borres ni reescribas los campos existentes; solo agrega `simple` (y corrige de paso algún error evidente si lo ves).

Criterio de redacción: el dueño no es mecánico y quiere entender rápido qué le pasa a su auto. Escribe como le explicarías a un amigo: directo, concreto, sin siglas sin explicar, sin "científico". Nada de relleno. En `si_falla.notaras` pon lo que la persona ve, oye, huele o siente al manejar, no el diagnóstico. En `puedo_seguir` sé honesto y prudente: `no` cuando hay riesgo para la seguridad o de dañar el motor (frenos, dirección, temperatura, presión de aceite, combustible que gotea).

`necesita` son prerrequisitos reales: lo que tiene que estar funcionando ANTES para que esta pieza o sistema funcione (energía, fluido, señal, movimiento). Usa ids que existan en `research/parts.json` (los ids cambiaron hace poco: revísalo, no confíes en la memoria). `cuando_funciona.estado` debe reflejar cuándo esa pieza realmente entra a trabajar en este auto.

Hazlo con un script o editando el JSON, como prefieras, pero el resultado debe ser JSON válido con las tildes correctas. Valida con `python3 data/validate_knowledge.py --v2 <tus sistemas>` hasta 0 errores. Otros agentes editan otros archivos de `data/knowledge/` al mismo tiempo: toca solo los tuyos. Archivos temporales en una subcarpeta propia de `/private/tmp/claude-501/s/011423777144/scratchpad/`.

Informe final de menos de 8 líneas: cuántas piezas cubriste, cuáles marcaste con `puedo_seguir: no`, y dudas.

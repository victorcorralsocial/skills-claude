# Los encargos de los 5 agentes

Copia cada encargo tal cual, pon la ficha del coche donde dice `[FICHA]` y lánzalos los 5 a la vez. Todos llevan las reglas comunes.

**Reglas comunes (añádelas a cada encargo):**
> Trabajas para la revisión orientativa de un coche de segunda mano que alguien quiere comprar en España. Usa solo WebSearch y WebFetch: no escribas scripts ni uses la terminal (salvo el agente 4, para `costes.py`). Algunos portales (coches.net, Milanuncios, Wallapop) bloquean la lectura automática: usa los fragmentos que salen en el buscador y lee AutoScout24, Autocasión, Flexicar, OcasionPlus, Clicars u otros que se dejen. No inventes ninguna cifra: cada número lleva su fuente con enlace y su fecha. Si no encuentras algo, escribe «sin datos» y sigue. Euros y km, formato español. No busques ni escribas nombres de particulares. Como mucho 8 búsquedas y lecturas en total, lanzadas en paralelo cuando puedas; si una página da 403 o tarda, pasa a otra fuente. Mejor un dato con su fuente que tres sin terminar. Termina con un bloque ```json con tu parte (formato abajo) y la lista de fuentes.

---

## 1. Precio frente al mercado (30 %)
> Eres comprador profesional de coches de ocasión en España. Coche: [FICHA]
> 1. Busca **6-10 coches parecidos en venta** en portales españoles: mismo modelo y generación, mismo motor (o el más parecido), ±1 año y ±25.000 km. Para cada uno: título corto, año, km, precio al contado, tipo de vendedor (profesional o particular), portal y enlace.
> 2. Ajusta por km, año, acabado, cambio y garantía. Explica en una línea cada ajuste.
> 3. Estima **cuánto vale**: mínimo, medio y máximo en euros (para un profesional con garantía, si el anuncio es de un profesional). Ten en cuenta que en los coches se suele negociar algo del precio pedido.
> 4. Nota 0-100: 85-100 el precio pedido está por debajo del valor; 70-84 en el valor; 40-69 entre un 3 % y un 12 % por encima; <40 más de un 12 % por encima. Baja la confianza si hay menos de 4 comparables buenos.
> JSON: `{"nota": n, "confianza": "alta|media|baja", "valor": {"min","medio","max"}, "comparables": [{"titulo","anio","km","precio","vendedor","fuente","enlace"}], "lectura": "2-3 frases", "resumen": "1 frase"}`

## 2. El modelo: fallos conocidos y mantenimiento (25 %)
> Eres mecánico con muchos años de taller en España. Coche: [FICHA]
> 0. Primero fija **la generación y el código del motor** (por ejemplo, Qashqai J11 de 2014-2021 con el 1.3 DIG-T de 2018-2021) y no mezcles fallos de otras generaciones ni de otros motores del mismo modelo. Busca también en inglés con el código del motor: hay más datos.
> 1. **Fallos conocidos** de ese motor, esa caja y esos años: qué falla, a cuántos km suele salir, qué síntoma notas y cuánto cuesta arreglarlo en un taller en España (rango, con fuente). Solo los que repiten varias fuentes (prensa del motor, foros grandes, fabricante); di si es frecuente o raro. Si no hay fallos conocidos, dilo así («fiable según…»), que también es un dato.
> 2. **Llamadas a revisión** de ese modelo y años (DGT, fabricante, base europea Safety Gate). Recuerda que el informe gratuito de la DGT con la matrícula dice si tiene alguna pendiente.
> 3. **Mantenimiento por kilómetros:** di primero si la distribución es de **correa o cadena** y cuándo se cambia. Después, qué toca a los km que tiene o en los próximos 30.000 km (distribución, embrague, frenos, neumáticos, aceite de la caja, batería…), según el plan del fabricante o fuentes fiables, con su coste aproximado. Marca lo que **ya debería estar hecho** y hay que pedir la factura.
> 4. Nota 0-100 del modelo y de esta unidad a estos km: fiable y sin gastos gordos a la vista → 80+; algún gasto gordo próximo o fallo conocido frecuente → 50-69; fallo grave y caro típico de ese motor → <45.
> JSON: `{"nota": n, "fallos": [{"fallo","cuando","sintoma","coste","frecuencia"}], "llamadas_revision": [""], "mantenimiento": [{"que","cuando_km","coste","estado"}], "gasto_proximo": n, "lectura": "2 frases", "resumen": "1 frase"}`
> (`estado`: «ya tocaba: pide factura», «toca pronto» o «más adelante»; `gasto_proximo`: suma aproximada en € de lo que toca en los próximos 30.000 km.)

## 3. Papeles, etiqueta y garantía (15 %)
> Eres gestor administrativo en España y sabes de tráfico. Coche: [FICHA]
> 1. **Etiqueta ambiental de la DGT** que le corresponde por combustible y año (o la del anuncio, comprobándola con la tabla oficial) y qué significa en las **zonas de bajas emisiones** de las grandes ciudades (Madrid, Barcelona…) con una fuente oficial.
> 2. **ITV:** cuándo le toca por su antigüedad (turismos: la primera a los 4 años, luego cada 2 hasta los 10 y cada año desde los 10) y qué pedir (la tarjeta ITV y el último informe, que lleva los km).
> 3. **Informe de la DGT:** qué dice (titulares, cargas y embargos, km de las ITV, si está de baja o es de alquiler), dónde se pide y **cuánto cuesta**: comprueba en la sede de la DGT la tasa vigente y que hay un informe reducido gratis.
> 4. **Garantía:** si vende un profesional, la garantía legal de un bien de segunda mano según el texto refundido de la Ley General para la Defensa de los Consumidores y Usuarios (RDL 1/2007, tras la reforma de 2022): plazo general, mínimo que se puede pactar y qué cubre. Compárala con la que anuncia. Si vende un particular, dilo (solo vicios ocultos del Código Civil).
> 5. Nota 0-100: etiqueta C o mejor, garantía igual o mejor que la legal y nada raro → 80+; etiqueta B o garantía que es solo la mínima → 55-75; sin etiqueta o sin garantía → <50.
> JSON: `{"nota": n, "etiqueta": "", "zbe": "", "itv": "", "informe_dgt": {"que_dice","donde","tasa"}, "garantia": {"anunciada","legal","lectura"}, "pedir": [""], "resumen": "1 frase"}`

## 4. Lo que pagas de verdad (15 %)
> Eres asesor de compras de coches en España. Coche: [FICHA]
> 1. **Impuesto:** si vende un **profesional**, la venta lleva IVA (normalmente incluido o en el régimen de bienes usados) y **no pagas ITP**; si vende un **particular**, pagas el ITP de tu comunidad: base = valor de la tabla de Hacienda para ese modelo (Orden de precios medios de venta vigente, HAC/1501/2025 para 2026) × % de depreciación por años de uso, por el tipo de la comunidad. Busca el valor de tabla y el tipo, y calcula con `python3 [RUTA]/scripts/costes.py itp --valor-tabla V --matriculacion AAAA-MM --tipo T`.
> 2. **Transferencia:** la tasa de la DGT vigente (búscala en la sede de la DGT) y si el anuncio la incluye o te la cobra el concesionario (gestión).
> 3. **Seguro:** un rango aproximado al año (terceros ampliado y todo riesgo) para ese modelo y año, de un comparador o una fuente con fecha. Di que depende del conductor.
> 4. **Financiación:** si el anuncio da precio financiado o condiciones (entrada, meses, cuota, comisión, TIN, TAE), calcula el coste real con `python3 [RUTA]/scripts/costes.py financiacion --contado P --cuota C --meses N --entrada E --comision X` y compáralo con pagar al contado. Si el precio más bajo **solo vale financiando** y el anuncio no da el interés, **no supongas una TAE**: calcula a partir de qué interés financiar sale más caro que el contado con `python3 [RUTA]/scripts/costes.py umbral --contado P --financiado F --meses N` (si no dice los meses, usa los que diga el texto o 72 y dilo) y explícalo así. Dilo claro: ese precio no es el del coche.
> 5. Nota 0-100: precio claro, sin obligación de financiar y gastos normales → 80+; financiación cara (TAE > 9 %) o gastos escondidos → 50-65; precio solo válido financiando → <45.
> JSON: `{"nota": n, "costes": [{"concepto","importe","nota"}], "total_primer_anio": n, "financiacion": {"contado","precio_financiado","financiado_total","sobrecoste","tae","meses","cuota","tin_umbral","lectura"}, "seguro": {"min","max","fuente"}, "lectura": "2 frases", "resumen": "1 frase"}`
> (Sin financiación en el anuncio, `financiacion` vacío.)

## 5. El anuncio y la letra pequeña (15 %)
> Eres el amigo que ha comprado diez coches de segunda mano y lee todo. Coche: [FICHA] (con el texto del anuncio).
> 1. **Lo que no cuadra:** cifras distintas del mismo dato (km, año, garantía, precio), km bajos o altos para el año (media en España ~15.000 km al año), un certificado o una marca que no pega, fotos que no enseñan algo.
> 2. **La letra pequeña:** «precio financiado» o «precio con financiación obligatoria», «IVA deducible», «sin garantía», «gastos de transferencia no incluidos», «precio de exposición», entrada, comisiones, «hasta X años de garantía» (¿cuánto de verdad?), reserva y si se devuelve.
> 3. **El vendedor:** profesional o particular; valoraciones de la tienda si salen en el anuncio. Sin nombres de personas.
> 4. Preguntas concretas para el vendedor y qué mirar en la prueba que salen del anuncio.
> 5. Nota 0-100: anuncio claro y completo → 80+; alguna cifra que no cuadra o condición escondida → 50-70; varias o una grave → <45.
> JSON: `{"nota": n, "no_cuadra": [""], "letra_pequena": [{"dice","significa"}], "vendedor": "", "preguntas": [""], "prueba": [""], "resumen": "1 frase"}`

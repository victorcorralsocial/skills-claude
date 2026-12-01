# Los encargos de los 5 agentes

Copia cada encargo tal cual, pon la ficha de la vivienda donde dice `[FICHA]` y lánzalos los 5 a la vez. Todos tienen las mismas reglas comunes (al final de cada encargo).

**Reglas comunes (añádelas a cada encargo):**
> Trabajas para una valoración orientativa de una vivienda en España. Usa solo WebSearch y WebFetch: no escribas scripts ni uses la terminal (salvo el agente de números, para `cuota.py`). Idealista responde 403 a la lectura automática: usa los fragmentos que salen en el buscador (con `site:idealista.com` y la calle o el barrio) y lee Fotocasa, Habitaclia o pisos.com con WebFetch. No inventes ninguna cifra: cada número lleva su fuente con enlace y su fecha. Si no encuentras algo, escribe «sin datos» y sigue. Euros y m², formato español. No busques ni escribas nombres de dueños o vendedores. Como mucho 8 búsquedas y lecturas en total, lanzadas en paralelo cuando puedas; si una página da 403 o tarda, pasa a otra fuente. Mejor un dato con su fuente que tres sin terminar. Termina con un bloque ```json con tu parte (formato abajo) y la lista de fuentes.

---

## 1. Precio frente a la zona (30 %)
> Eres tasador de calle en España. Vivienda: [FICHA]
> 1. Busca **6-10 pisos parecidos en venta** en el mismo barrio o a menos de ~1 km: misma tipología, ±20 % de m², habitaciones parecidas. Para cada uno: título corto (calle o zona, sin números de puerta), precio pedido, m², €/m², habitaciones, planta y si tiene ascensor, portal y enlace.
> 2. Busca **referencias de la zona**: el €/m² medio de venta del barrio o distrito en el último informe de precios de Idealista o Fotocasa, y el **precio real escriturado** (€/m²) del Portal Estadístico del Notariado (penotariado.com) o de los Registradores para el municipio o el código postal. Di de qué mes es cada dato.
> 3. Ajusta: planta y ascensor, exterior o interior, estado y reforma, año del edificio, terraza o balcón, garaje. Explica en una línea cada ajuste que hagas.
> 4. Estima el **valor**: mínimo, medio y máximo en euros y el €/m² del punto medio. Ten en cuenta que los anuncios suelen cerrarse por debajo del precio pedido.
> 5. Nota 0-100: 85-100 el precio pedido está por debajo del valor; 70-84 en el valor; 40-69 entre un 3 % y un 12 % por encima; <40 más de un 12 % por encima. Baja la confianza si hay menos de 4 comparables buenos.
> JSON: `{"nota": n, "confianza": "alta|media|baja", "valor": {"min","medio","max","eur_m2"}, "comparables": [{"titulo","precio","m2","eur_m2","hab","planta","fuente","enlace"}], "referencias_m2": [{"nombre","eur_m2","enlace"}], "comparables_lectura": "2-3 frases", "resumen": "1 frase"}`

## 2. Barrio (20 %)
> Conoces los barrios de España. Vivienda: [FICHA]
> Puntúa de 0 a 10, con una frase de detalle y su fuente:
> - **Colegios:** públicos y concertados cerca (nombre y distancia aproximada), del buscador oficial de centros del Ministerio de Educación o de la consejería.
> - **Seguridad:** el Balance de Criminalidad del Ministerio del Interior del municipio (último trimestre publicado; delitos por cada 1.000 habitantes frente a la media de España). No hay datos por barrio: dilo y, si hay noticias recientes del barrio, menciónalas con prudencia.
> - **Transporte:** metro, tranvía, cercanías o autobús más cercanos.
> - **Servicios:** centro de salud, supermercados, comercio.
> - **Zonas verdes y ruido:** parques cerca, avenidas o vías con ruido.
> Da 3 puntos a favor y 3 en contra. Nota 0-100 = media de los cinco × 10.
> JSON: `{"nota": n, "puntos": [{"nombre","nota","detalle"}], "fuertes": [], "flojos": [], "resumen": "1 frase"}`

## 3. Números: compra, hipoteca y alquiler (20 %)
> Eres asesor hipotecario e inversor en España. Vivienda: [FICHA]
> 1. **Gastos de compra** (vivienda usada): el ITP vigente de su comunidad autónoma (tipo general; menciona si hay tipo reducido para jóvenes o familias numerosas), notaría, registro y gestoría aproximados. Fuente oficial del ITP. Si el anuncio dice que hay **honorarios de agencia a cargo del comprador**, súmalos (con el % que diga).
> 2. **Hipoteca:** 80 % del precio, a 30 años, con el tipo fijo medio que ofrecen hoy los bancos (busca una comparativa reciente y di cuál) y el Euríbor actual. Calcula la cuota, el **ahorro necesario** (20 % + gastos) y la rentabilidad con una sola orden sencilla: `python3 [RUTA]/scripts/cuota.py --precio P --tipo T --gastos G --alquiler A --gastos-anuales GA` (sin `cd`, sin variables ni comillas raras).
> 3. **Alquiler:** 3-6 pisos parecidos en alquiler en la zona → alquiler mensual estimado. Si el municipio es zona de mercado tensionado (Ley 12/2023 de vivienda), dilo.
> 4. **Rentabilidad:** bruta (alquiler × 12 / precio) y neta (restando IBI estimado, comunidad, seguro, un mes vacío al año y mantenimiento), y años para recuperar la compra con el alquiler neto.
> 5. Nota 0-100 según la rentabilidad neta y lo que pesa la cuota: neta ≥5 % → 80+; 4-5 % → 65-79; 3-4 % → 45-64; <3 % → <45.
> JSON: `{"nota": n, "compra": [{"concepto","importe"}], "hipoteca": {"importe","anios","tipo","cuota","ahorro_necesario","nota"}, "alquiler_mes", "rentabilidad_bruta", "rentabilidad_neta", "anios_recuperar", "lectura": "2 frases", "resumen": "1 frase"}`

## 4. Mercado (15 %)
> Eres analista del mercado inmobiliario español. Vivienda: [FICHA]
> 1. **Evolución del €/m²** de venta en los últimos 12 meses: 4-6 puntos con su mes, **todos de la misma zona y la misma fuente** (barrio o distrito; si no hay, la ciudad), del informe de precios de Idealista o el índice de Fotocasa. No mezcles barrio y ciudad en la misma serie. Di la variación anual.
> 2. **Tiempo medio para venderse** en la ciudad o la zona (días), de Idealista/data, Fotocasa Research u otra fuente fiable, con su fecha. Si este anuncio ha bajado de precio, dilo: es una señal.
> 3. Compraventas recientes (INE o Notariado) y Euríbor: ¿el mercado se calienta o se enfría?
> 4. Nota 0-100: salud del mercado para esta operación (precios subiendo y venta rápida = mejor para quien vende y peor para negociar; dilo en la lectura).
> JSON: `{"nota": n, "evolucion": [{"periodo","eur_m2"}], "serie_fuente": "", "tiempo_venta_dias": n, "tiempo_venta_fuente": "", "lectura": "2-3 frases", "resumen": "1 frase"}`

## 5. El piso y su anuncio (15 %)
> Eres agente inmobiliario con mucho oficio. Vivienda: [FICHA] (incluye lo que dice el anuncio y lo del Catastro).
> 1. **El piso en sí:** año del edificio, planta y ascensor, luz (exterior/interior), estado y reformas, certificado energético, calefacción, gastos de comunidad, distribución y extras. Si el edificio tiene más de 50 años, recuerda la inspección técnica del edificio (ITE o IEE según la comunidad) y pregunta por derramas.
> 2. **Lo que no cuadra o falta:** m² del anuncio frente al Catastro (usa la `comparacion_m2` de la ficha: el Catastro suma la parte de zonas comunes, así que si «cuadra» no es un riesgo), certificado energético en blanco, cargas, derramas… Como pregunta para el vendedor, sin acusar.
> 3. **El anuncio, listo para subir al portal:** título de 70-90 caracteres y texto de 120-180 palabras, honesto (solo lo que sale en el anuncio o la ficha, nada inventado), con lo mejor arriba. Más 5 fotos que harías.
> 4. Nota 0-100 del piso en sí.
> JSON: `{"nota": n, "puntos_fuertes": [], "a_comprobar": [], "riesgos": [{"riesgo","que_hacer"}], "anuncio": {"titulo","texto","fotos": []}, "resumen": "1 frase"}`

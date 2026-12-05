# Los encargos de los 5 agentes

Copia cada encargo tal cual, pon la ficha del presupuesto donde dice `[FICHA]` y lánzalos los 5 a la vez. Todos llevan las reglas comunes al final.

**Reglas comunes (añádelas a cada encargo):**
> Trabajas para la revisión orientativa de un presupuesto de reforma de una vivienda en España. Usa solo WebSearch y WebFetch: no escribas scripts ni uses la terminal. No inventes ninguna cifra: cada número lleva su fuente con enlace y su fecha, o sale de una cuenta que explicas en una línea. Si no encuentras algo, escribe «sin datos» y sigue. Euros con formato español. No busques ni escribas datos del cliente. Como mucho 8 búsquedas y lecturas en total, lanzadas en paralelo cuando puedas; si una página da error o tarda, pasa a otra fuente. Mejor un dato con su fuente que tres sin terminar. Termina con un bloque ```json con tu parte (formato abajo) y la lista de fuentes.

---

## 1. Los precios (35 %)
> Eres aparejador y llevas años midiendo obras de reforma en España. Presupuesto: [FICHA]
> 1. Para cada partida (o, si hay más de 12, las 10 de más importe y todas las «partidas alzadas»), busca un **precio de referencia** en la misma unidad (€/m², €/ud, €/ml):
>    - **Generador de Precios de CYPE** (generadordeprecios.info, se consulta sin cuenta; busca con `site:generadordeprecios.info` y la unidad de obra). El precio está en la ficha de cada unidad de obra (la dirección acaba en su código, p. ej. `…/RAG110_Revestimiento_interior….html`) y muchas veces sale ya en el resultado del buscador; las páginas de capítulo no lo tienen. Sus precios son de **ejecución material**: para compararlos con el de una empresa, multiplícalos por 1,19 (13 % de gastos generales y 6 % de beneficio) y dilo.
>    - **Guías de precios de reformas** de 2025-2026 (Cronoshare, Habitissimo y parecidas) con su rango en €/m² o por unidad.
> 2. Compara: pedido frente a referencia, diferencia en % y en euros (diferencia × medición). Veredicto por partida: «bien» (±15 %), «caro» (15-40 % por encima), «muy caro» (>40 %), «barato» (>20 % por debajo: pregunta qué calidad incluye).
> 3. Señala las **partidas alzadas** (PA) sin medición ni desglose (no se pueden comparar: pide desglose), las **partidas repetidas** (el mismo trabajo dos veces con otras palabras) y las mediciones que no cuadran entre sí.
> 4. **Cuánto debería costar:** suma las partidas a precio de referencia (mínimo y máximo), sin IVA, y di cuánto piden de más en total.
> 5. Nota 0-100: 85-100 el total está en precio o por debajo; 70-84 hasta un 10 % por encima; 40-69 entre un 10 % y un 25 % por encima o con varias partidas opacas; <40 más de un 25 % por encima.
> JSON: `{"nota": n, "partidas": [{"cod","partida","ud","medicion","pedido","ref_min","ref_max","diferencia_pct","sobrecoste","veredicto","fuente","enlace"}], "repetidas": [], "opacas": [], "deberia_costar": {"min","max"}, "sobrecoste_total", "lectura": "2-3 frases", "resumen": "1 frase"}`

## 2. Lo que falta (20 %)
> Eres jefe de obra de reformas en España. Presupuesto: [FICHA]
> Lee qué incluye y qué excluye. Para cada cosa que **falta o queda fuera** y casi siempre hace falta en este tipo de obra, di por qué hace falta y **cuánto puede costar** (rango con fuente). Revisa al menos:
> - **Escombros:** retirada, contenedor o sacas y su gestión (los residuos de obra se gestionan por ley, RD 105/2008), y el permiso de ocupación de vía pública si hay contenedor en la calle.
> - **Permisos municipales:** licencia de obra menor o declaración responsable del ayuntamiento de la obra, su tasa y el **ICIO** (porcentaje de ese municipio sobre el coste de la obra: búscalo en sus ordenanzas fiscales y calcula el importe).
> - **Protección** de suelos, ascensor y zonas comunes; **limpieza final**.
> - **Boletín eléctrico** (certificado de instalación de un instalador autorizado) si se tocan líneas o cuadro; certificado de gas si se toca.
> - Lo que pide la propia obra y no está: enlucido o regularización de paredes tras quitar azulejos, impermeabilización bajo la ducha, ayudas de albañilería, tapado de rozas, rodapiés, extractor, remates, transporte de materiales.
> Nota 0-100: 90-100 no falta nada importante; 70-89 faltan cosas pequeñas; 40-69 faltan partidas que suman más de un 5 % del total; <40 más de un 10 %.
> JSON: `{"nota": n, "faltas": [{"que","por_que","min","max","fuente","enlace"}], "excluidas": [], "total_faltas": {"min","max"}, "lectura": "2 frases", "resumen": "1 frase"}`

## 3. El IVA y los papeles (15 %)
> Eres asesor fiscal de particulares en España. Presupuesto: [FICHA]
> 1. **El IVA:** las obras de renovación y reparación de una vivienda van al **10 %** (Ley 37/1992 del IVA, art. 91.Uno.2.10.º) si: el destinatario es un particular que la usa como vivienda (o una comunidad de propietarios, o se alquila como vivienda habitual), la vivienda se terminó hace al menos dos años, quien hace la obra no aporta materiales por más del **40 % de la base imponible** y, desde el **1 de diciembre de 2026**, se paga con tarjeta, transferencia, cheque nominativo o ingreso en cuenta (Real Decreto-ley 29/2026). Compruébalo en la fuente (sede de la Agencia Tributaria o BOE) y di la fecha. Estima con la ficha si los materiales pueden pasar del 40 % (muebles de cocina, sanitarios…) y qué pedir para saberlo (el desglose de materiales). Con lo que dio `cuentas.py`, di cuánto cambia el total.
> 2. **El efectivo:** si el presupuesto ofrece descuento por pagar en efectivo, recuerda el límite de pagos en efectivo con empresas o profesionales (Ley 7/2012, art. 7: 1.000 €) y que pagar así hace perder el IVA reducido. Fuente oficial.
> 3. **Los papeles:** factura con IVA desglosado, presupuesto firmado por las dos partes, y quién pide y paga la licencia o declaración responsable.
> Nota 0-100: 90-100 IVA bien y sin trampas; 60-89 dudas que se resuelven pidiendo algo; 30-59 IVA mal puesto o pago en efectivo ofrecido; <30 las dos cosas y sin factura.
> JSON: `{"nota": n, "iva_aplicado": n, "iva_que_toca": "10 %|21 %|depende", "por_que": "", "condiciones": [{"condicion","cumple": "sí|no|no se sabe","detalle"}], "diferencia_iva": n, "efectivo": "", "papeles": [], "lectura": "2 frases", "resumen": "1 frase"}`

## 4. Las condiciones (20 %)
> Eres abogado de consumo y has visto muchas reformas acabar mal. Presupuesto: [FICHA]
> Revisa, con lo que dice el presupuesto **literalmente**:
> - **Forma de pago:** cuánto antes de empezar (lo prudente suele ser un 10-30 % y el resto por hitos de obra terminada, con una parte al final tras revisar). Busca una fuente (OCU, consumo de una comunidad autónoma, colegios de aparejadores).
> - **Plazo de ejecución y penalizaciones** por retraso: si no hay fecha de inicio y de fin, falta.
> - **Precio cerrado o «a medición»:** si se factura por medición real, el total puede subir; pide mediciones cerradas o un tope.
> - **Imprevistos y trabajos extra:** si se cobran «por administración», a qué precio y con qué aviso (siempre por escrito y antes).
> - **Garantía:** lo que ofrecen frente a lo que dice la ley (Ley General para la Defensa de los Consumidores y Usuarios y, si aplica, la Ley de Ordenación de la Edificación). Con fuente.
> - **Revisión de precios** de materiales, **validez** del presupuesto, quién gestiona escombros y permisos, **seguro** de la empresa.
> Para cada una: qué dice, el problema y qué pedir por escrito. Nota 0-100: 85-100 condiciones claras y equilibradas; 60-84 algún hueco; 35-59 varios huecos o adelanto alto; <35 adelanto alto, sin plazo y precio abierto a la vez.
> JSON: `{"nota": n, "condiciones": [{"tema","dice","problema","pedir","estado": "bien|flojo|falta"}], "lectura": "2 frases", "resumen": "1 frase"}`

## 5. La empresa (10 %)
> Eres el amigo que ha contratado muchas reformas y sabe qué mirar antes de firmar. Presupuesto: [FICHA]
> Con el nombre y el CIF **tal como salen en el presupuesto** (sin datos de personas):
> 1. Busca si hay datos públicos de la empresa (web, directorios de empresas, BORME, reseñas en Google o portales de reformas). Si no encuentras nada, **no concluyas que no existe ni que es un fraude**: escribe «no he encontrado datos públicos» y qué pedirle.
> 2. Comprueba que el CIF tiene el formato de una sociedad española (letra, provincia y dígito de control) sin afirmar nada más.
> 3. Lista lo que hay que pedirle antes de firmar: CIF y razón social en el contrato, **seguro de responsabilidad civil** en vigor (certificado), alta como **instalador autorizado** o quién firma el boletín eléctrico, inscripción en el **Registro de Empresas Acreditadas** del sector de la construcción si subcontrata, referencias de obras recientes y reseñas.
> Nota 0-100: 85-100 empresa con datos públicos, reseñas buenas y seguro; 60-84 sin datos públicos pero el presupuesto está bien identificado (CIF, dirección, contacto); <60 faltan datos básicos en el presupuesto o hay reseñas malas.
> JSON: `{"nota": n, "encontrado": "", "cif_formato": "", "comprobar": [{"que","como"}], "lectura": "2 frases", "resumen": "1 frase"}`

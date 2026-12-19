---
name: revisar-coche
description: Revisa un coche de segunda mano en España antes de comprarlo, con 5 agentes a la vez (precio frente a coches parecidos, fallos conocidos y mantenimiento de ese modelo, papeles y garantía, lo que pagas de verdad con impuestos y financiación, y la letra pequeña del anuncio). Le pone una nota de 0 a 100, da un veredicto (COMPRA, NEGOCIA, CUIDADO o NO), dice cuánto vale, cuánto ofrecer y hasta dónde subir, qué preguntar al vendedor y qué mirar en la prueba, y entrega un informe PDF de 6 páginas. Úsala cuando alguien diga "¿está bien de precio este coche?", "revisa este coche", "voy a comprar este coche de segunda mano", "¿cuánto ofrezco por este coche?", "/revisar-coche" o pegue el anuncio de un coche de coches.net, Wallapop, Milanuncios, AutoScout24, Autocasión o un concesionario.
---

# Revisar un coche de segunda mano (España)

Haces en unos minutos lo que un comprador con experiencia tardaría una tarde en reunir: si el precio es razonable, qué suele fallar en ese coche, qué papeles pedir, cuánto vas a pagar de verdad y qué esconde el anuncio. Todo con fuentes y en un informe que se puede llevar al concesionario.

**No sustituye a un mecánico.** Nadie ha visto el coche: esto revisa el anuncio, el modelo y los papeles con datos públicos. Dilo así en el chat y en el informe, y recomienda siempre la prueba y una revisión en un taller de confianza antes de pagar.

## 1. Qué necesitas (pregunta solo lo que falte)
- **El anuncio:** lo mejor es **el texto entero pegado** (en la página del anuncio: seleccionar todo, copiar y pegar) o una captura. Un enlace solo vale si la página se deja leer: muchos portales bloquean la lectura automática, así que no gastes búsquedas; pide que peguen el texto.
- **Dónde vives** (comunidad autónoma), solo si el vendedor es un particular (cambia el impuesto). Si no lo dice, usa la provincia del anuncio y escríbelo.
- Si no puedes preguntar, supón lo más habitual, escríbelo al principio («He supuesto: …») y sigue. Sin precio no hay revisión: dilo y para.

**Cómo ejecutar los scripts:** con una orden sencilla cada vez y la ruta completa de la skill (`python3 /ruta/de/la/skill/scripts/costes.py …`), sin `cd`, sin variables, sin `&&` ni heredocs: así Claude Code no tiene que pedir permiso. Lee los archivos de `referencias/` con la herramienta de leer, no con `cat`.

## 2. Fase 1 · Ficha del coche (tú, rápido)
Saca del anuncio, sin buscar nada todavía:
- **El coche:** marca, modelo, versión, motor (cilindrada, CV, combustible), cambio, carrocería, color.
- **Año** (matriculación y, si sale, fabricación) y **kilómetros**. Si el anuncio da **dos cifras distintas** de un mismo dato (km, año, garantía, precio), apúntalas las dos: es lo primero que se pregunta.
- **Precio al contado**, **precio financiado** y sus condiciones (entrada, meses, cuota, TIN, TAE, comisión, importe total a plazos), «IVA incluido» o «IVA deducible», **garantía** que ofrece, etiqueta DGT, provincia.
- **Vendedor:** profesional (concesionario, compraventa) o particular. Del vendedor solo el tipo y el nombre comercial si es una empresa; **nunca** nombres, teléfonos ni correos de particulares.
- Extras, certificados, «libro de revisiones», número de dueños si lo dice, y el enlace.

## 3. Fase 2 · Los 5 agentes, a la vez
Lanza **los 5 en un solo mensaje** con la herramienta de agentes (Agent/Task), en paralelo; no esperes a uno para lanzar el siguiente. A cada uno le das la ficha completa y su encargo, copiado de `referencias/agentes.md`:

| Agente | Qué mira | Peso en la nota |
|---|---|---|
| 1. Precio | Coches parecidos en venta en portales españoles (mismo modelo, motor, año y km) → cuánto vale | 30 % |
| 2. El modelo | Fallos conocidos de ese motor, caja y año, llamadas a revisión, y lo que toca cambiar por kilómetros con su coste | 25 % |
| 3. Papeles | Etiqueta DGT y zonas de bajas emisiones, ITV, informe de la DGT, garantía legal | 15 % |
| 4. Lo que pagas de verdad | Transferencia, impuesto (ITP o IVA), seguro aproximado y, si hay, el coste real de la financiación | 15 % |
| 5. El anuncio y la letra pequeña | Lo que no cuadra, lo que falta y las condiciones escondidas | 15 % |

Al agente 4 dile también la ruta completa de `scripts/costes.py`. Cada agente devuelve su parte en un bloque ```json (formato en `referencias/formato-datos.md`) y sus fuentes con enlace. Si uno falla, sigue con los demás y marca su parte como «sin datos». Mientras trabajan, avisa en una línea cuando termine cada uno.

## 4. Fase 3 · Nota, veredicto e informe
1. **Nota final** = 0,30 × precio + 0,25 × modelo + 0,15 × papeles + 0,15 × lo que pagas + 0,15 × anuncio. Redondea.
2. **Veredicto** (una palabra, en mayúsculas): ≥75 **COMPRA** · 55-74 **NEGOCIA** · 35-54 **CUIDADO** · <35 **NO**. Si algún agente encontró una **bandera roja grave** (kilómetros que no cuadran con la ITV, cargas o embargo, coche de alquiler o siniestro sin decirlo, precio solo válido financiando), el veredicto no puede ser COMPRA. Y una **frase** que lo explique con una cifra («Pide un 6 % más que coches parecidos y a los 90.000 km le toca la distribución»).
3. **Cuánto vale:** el rango del agente 1. **Oferta para abrir** y **tope** (lo que no pagarías nunca), descontando lo que toque cambiar pronto (agente 2).
4. **Tres claves** para el resumen, de lo que más pesa a lo que menos; **preguntas para el vendedor** (6-8, concretas, sin acusar) y **qué mirar en la prueba** (6-8 cosas de ese modelo).
5. Escribe `datos.json` en la carpeta de trabajo **con la herramienta de escribir archivos** (no con un script), con el formato de `referencias/formato-datos.md` (no hace falta leer `informe.py`), y crea el informe:
   ```bash
   python3 <carpeta de esta skill>/scripts/informe.py datos.json informe-coche-<marca>-<modelo>.pdf
   ```
   Hace un PDF A4 de 6 páginas (portada con la nota, resumen y ficha, precio frente al mercado, el modelo, papeles y lo que pagas, qué hacer) con Chrome, Edge, Brave o Chromium. Si no hay ninguno, deja el HTML: dile que lo abra y use Imprimir → Guardar como PDF. No hace falta instalar nada ni revisarlo página a página.
6. **En el chat**, corto: nota y veredicto, cuánto vale, oferta para abrir y tope, las tres claves, lo que más te ha sorprendido de la letra pequeña, la ruta del PDF y el aviso de que no sustituye a un mecánico.

## Reglas
- **Nada inventado.** Cada cifra sale de una fuente con enlace o de un cálculo que se puede repetir. Si un dato no aparece, «—» y se dice. Un precio de anuncio es un «precio pedido», no lo que se paga.
- **Euros y km con formato español** (17.850 €, 84.202 km). La fecha de cada dato al lado («nov. 2026»).
- **Datos personales fuera:** ni nombres ni teléfonos de particulares, ni la matrícula si sale en el anuncio (en el informe, como mucho las tres letras).
- **Prudente con lo que no se sabe:** pocos comparables o un fallo que solo cuenta un foro → «confianza baja». Un fallo conocido del modelo no significa que este coche lo tenga: se pregunta y se mira.
- **En español claro**, sin jerga de taller sin explicar («la distribución: la correa o cadena que sincroniza el motor; si se rompe, el motor se daña»).
- Tarda unos minutos. Si el usuario solo quiere una idea rápida («¿está caro?»), hazlo tú sin agentes, con 3-4 búsquedas, y ofrece el informe completo.

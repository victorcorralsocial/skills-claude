# Las normas que usa /contable (España, territorio común)

Comprobadas en el BOE y la sede de la AEAT el 10-12-2026. Abreviaturas: **LIVA** = Ley 37/1992 del IVA · **RIVA** = su reglamento (RD 1624/1992) · **RF** = Reglamento de facturación (RD 1619/2012) · **LIRPF** = Ley 35/2006 · **RIRPF** = RD 439/2007 · **LIS** = Ley 27/2014 (el IRPF de actividades remite a ella, art. 28.1 LIRPF).

Enlaces: LIVA https://www.boe.es/buscar/act.php?id=BOE-A-1992-28740 · RF https://www.boe.es/buscar/act.php?id=BOE-A-2012-14696 · LIRPF https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764 · RIRPF https://www.boe.es/buscar/act.php?id=BOE-A-2007-6820 · LIS https://www.boe.es/buscar/act.php?id=BOE-A-2014-12328 · RIVA https://www.boe.es/buscar/act.php?id=BOE-A-1992-28925 (añade `#aNN` para ir al artículo).

**No se aplica** a Canarias (IGIC), Ceuta y Melilla (IPSI), ni a País Vasco y Navarra (normativa foral propia del IRPF). Si la persona es de ahí, dilo al principio y revisa solo la forma de las facturas.

## 1. ¿Vale como factura? (RF)

| Documento | Qué lleva | ¿Sirve para deducir el IVA? | ¿Sirve como gasto en la renta? |
|---|---|---|---|
| **Factura completa** (RF art. 6) | Número y serie, fecha, nombre y **NIF del emisor**, nombre y **NIF del cliente**, domicilio de los dos, descripción, base, tipo, **cuota separada**, total; menciones especiales si toca («inversión del sujeto pasivo», exención) | Sí, si el gasto es de la actividad | Sí |
| **Factura simplificada «cualificada»** (RF art. 7.2) | Lo del ticket + **NIF y domicilio del cliente** + **cuota separada** | Sí (LIVA 97.Uno) | Sí |
| **Ticket / factura simplificada normal** (RF art. 7.1) | Número, fecha, **NIF del emisor**, tipo («IVA incluido» vale), total | **No** (no lleva tus datos) | Sí, si el gasto es deducible: el IVA que no se deduce cuenta como más gasto |
| **Sin NIF del emisor** | — | No | No vale como factura (RF 7.1.d): hay que pedirla |
| **A nombre de otra persona** | — | No | No te sirve: hay que pedir que la rehagan a tu nombre |

- **Límite del ticket:** 400 € IVA incluido; 3.000 € en comercio minorista, hostelería, transporte de personas, peluquería, aparcamiento, peajes y otros (RF art. 4).
- **Rectificativa:** si falta un requisito o la cuota está mal, se pide factura rectificativa; hasta entonces ese IVA no se deduce (RF art. 15; LIVA 97). Cambiar un ticket por una factura completa **no** es rectificativa (RF art. 15.6): basta con pedirla.
- **Comprobar el NIF:** DNI = 8 cifras + letra (resto de dividir entre 23); NIE = X/Y/Z + 7 cifras + letra; CIF = letra + 7 cifras + control. `gastos.py` lo comprueba.

## 2. El IVA

- **Tipos:** 21 % general (LIVA 90) · 10 % hostelería y restauración, transporte de viajeros (taxi), alimentación que no va al 4 %, agua (LIVA 91.Uno) · **4 %** pan, leche, huevos, frutas y verduras, aceite de oliva, **libros, periódicos y revistas** (también digitales), medicamentos (LIVA 91.Dos).
- **Rebajas temporales de 2026:** luz y gas al 10 % en algunos meses, condicionado al IPC (RDL 7/2026 art. 42, RDL 18/2026 y RDL 25/2026). **Los carburantes volvieron al 21 % desde el 1-07-2026**: los RDL posteriores rebajan el Impuesto sobre Hidrocarburos, no el IVA. Una factura de luz o gas al 10 % en 2026 puede estar bien: no la marques como error.
- **Solo se deduce lo afecto** directa y exclusivamente a la actividad (LIVA 95.Uno). Bienes de inversión de uso mixto: en proporción. **Coche de turismo:** se presume el 50 % (LIVA 95.Tres), y el combustible sigue la misma regla, siempre con factura a tu nombre.
- **Nunca se deduce** (LIVA 96): alimentos, bebidas y tabaco; espectáculos y ocio; regalos y atenciones a clientes. Hostelería, restaurantes y viajes, **solo si el gasto es deducible en el IRPF**.
- **Hace falta la factura** que cumpla los requisitos (LIVA 97): un ticket sin tus datos no deja deducir el IVA.
- **Proveedor extranjero sin IVA (software, publicidad, suscripciones):** inversión del sujeto pasivo (LIVA 69.Uno.1.º y 84.Uno.2.º). Declaras tú el IVA al 21 % y, si el gasto es de la actividad, lo deduces a la vez: sale neutro.
  - Proveedor de la **UE**: modelo 303, casillas **10-11** (devengado) y **36-37** (deducible), y además el **modelo 349** (RIVA art. 79).
  - Proveedor de **fuera de la UE**: casillas **12-13** (devengado) y su casilla de deducible; que lo confirme el gestor.
- **Recargo de equivalencia y régimen simplificado (módulos):** si la persona está en ellos, no deduce como aquí: dilo y no calcules el IVA deducible.

## 3. ¿Desgrava en la renta? (IRPF, estimación directa)

- **Regla de oro:** el gasto tiene que estar **vinculado a la actividad**, justificado con factura y **anotado en el libro** (LIRPF 28; LGT 106.4; RIRPF 68).
- **Uso mixto** (algo que usas también para lo personal): en el IRPF no está afecto, salvo uso privado accesorio y notoriamente irrelevante (LIRPF 29; RIRPF 22).
  - **Coche de turismo o moto:** solo si es de uso **exclusivo** (RIRPF 22.4). Si no, ni gasolina, ni parking, ni reparaciones (excepciones: comerciales, autoescuelas, taxis, mensajería…).
  - **Línea de móvil:** solo si es **exclusiva** de la actividad (Manual Renta AEAT, «Suministros»). El teléfono en sí se amortiza.
  - **Luz, agua, gas e internet de casa**, si trabajas en casa: 30 % × (m² del despacho ÷ m² de la casa) (LIRPF 30.2.5.ª b).
- **Comidas del propio autónomo:** en un restaurante, pagadas con tarjeta u otro medio electrónico, en el desarrollo de la actividad y con un máximo de **26,67 €/día** en España (53,34 € si se duerme fuera) o 48,08 € / 91,35 € en el extranjero (LIRPF 30.2.5.ª c; RIRPF 9). Comidas de dos o más personas: no es su manutención, sino **atención a clientes**, que deduce hasta el **1 % de la facturación** del año (LIS 15.e).
- **Compras del súper, ropa normal, ocio, multas y recargos:** no (LIRPF 28; LIS 15.c-e).
- **Libros, cursos y cuotas profesionales:** sí, si tienen que ver con la actividad (Manual Renta AEAT).
- **Equipos y muebles:** el ordenador o la silla **se amortizan** (no entran de golpe): equipos informáticos hasta el 26 % al año, mobiliario hasta el 10 % (tabla simplificada). Lo de poco valor (hasta 300 € por elemento, con un máximo de 25.000 € al año) puede entrar de golpe en la directa simplificada (LIS 12.3.e, por remisión). Si dudas, márcalo y que lo decida el gestor.
- **El IVA que no se deduce** (el de un ticket, por ejemplo) **es más gasto** en el IRPF, si el gasto es deducible (criterio AEAT, Manual Renta, «Tributos fiscalmente deducibles»).

## 4. El libro registro de facturas recibidas (formato de la AEAT)

La AEAT publica un formato único de libros registro de IVA e IRPF y una plantilla Excel (https://sede.agenciatributaria.gob.es/Sede/iva/libros-registro.html). `gastos.py excel` hace una hoja **RECIBIDAS_GASTOS** con sus columnas (fecha de expedición, fecha de operación, concepto de gasto con su código, número de factura, NIF y nombre del emisor, total, base, tipo, cuota, cuota deducible, gasto deducible…), solo con los gastos que están listos.

Códigos de concepto de gasto (los que usa la skill):

| Código | Concepto | Ejemplos |
|---|---|---|
| G01 | Compra de existencias | Material que se revende |
| G03 | Otros consumos de explotación | Material de oficina, periféricos pequeños, combustible |
| G11 | Manutención del titular | Comidas propias con los límites |
| G12 | Arrendamientos y cánones | Alquiler del local, coworking |
| G13 | Reparaciones y conservación | Arreglos del equipo |
| G17 | Telefonía e internet | Línea exclusiva de trabajo |
| G19 | Servicios de profesionales independientes | Gestor, abogado, diseñador externo |
| G20 | Primas de seguros | Responsabilidad civil |
| G22 | Otros servicios exteriores | Software, imprenta, taxi, libros, publicidad |
| G24 | Otros gastos financieros | Comisiones del banco |
| G26 | Otros tributos deducibles | IAE, tasas |
| G31 | Amortización de equipos informáticos | Ordenador, pantalla |
| G37 | Otros conceptos deducibles | Lo que no encaja en otro |
| G45 | Seguridad Social del titular | Cuota de autónomos |
| GY4 | Suministros | Luz, agua, internet de casa (30 %) |

## 5. Plazos que conviene saber

- IVA trimestral (modelo 303): del 1 al 20 de abril, julio y octubre, y del 1 al 30 de enero el cuarto trimestre.
- Las facturas recibidas se guardan **4 años** (plazo de prescripción, LGT art. 66) y, si es un bien que se amortiza, hasta 4 años después de la última amortización.

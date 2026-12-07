# Normas del IRPF de 2026 que importan antes del 31-12 (comprobadas en el BOE el 06-12-2026)

Esto es lo de partida, con su fuente. Los agentes lo usan y **solo buscan fuera lo que no esté aquí** (sobre todo, las deducciones de cada comunidad) o lo que tengan que confirmar. Las escalas y los mínimos de todas las comunidades de régimen común ya están dentro de `scripts/renta.py`.

## Las cuentas
- Escala estatal ([LIRPF art. 63](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a63)) + escala de la comunidad, cada una con su mínimo personal y familiar. Ahorro: 19 % hasta 6.000 €, 21 % hasta 50.000, 23 % hasta 200.000, 27 % hasta 300.000 y 30 % ([arts. 66 y 76](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a66)).
- Gastos del trabajo ([art. 19](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a19)): Seguridad Social, sindicato, **colegio profesional cuando la colegiación es obligatoria (hasta 500 €, RIRPF art. 10)**, defensa jurídica laboral (300 €) y 2.000 € de otros gastos. El colegio y el sindicato **no suelen venir en el borrador** si no los descuenta la nómina.
- Autónomos en estimación directa simplificada: en 2026, provisiones y gastos de difícil justificación del **10 % con un máximo de 3.000 €** ([DA 67](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764)).
- El ahorro de una medida es **el impuesto sin ella menos el impuesto con ella**: lo calcula `renta.py`. Nada de «aportación × 30 %» a ojo.

## Planes de pensiones ([arts. 51 y 52](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a52))
- Reducen la base general: el menor de **1.500 €** o el **30 %** de los rendimientos netos del trabajo y de actividades.
- **Plan de empleo** (el de la empresa): el límite sube hasta **8.500 €** con lo que pone la empresa más lo que ponga el trabajador **al mismo plan**, con este tope para el trabajador: si la empresa pone ≤ 500 €, 2,5 veces lo de la empresa; de 500,01 a 1.500 €, 1.250 + 0,25 × (empresa − 500); más de 1.500 €, lo mismo que la empresa; multiplicador 1 si cobra más de 60.000 € de esa empresa. Ejemplo: empresa 600 € → trabajador hasta **1.275 €**, además de los 1.500 € del individual. Lo de la empresa sale en la nómina como «aportación del promotor» o similar.
- **Autónomos:** hasta **4.250 € más** en un plan de empleo simplificado de autónomos (PPES) o un plan sectorial. Un plan individual normal no sirve para ese extra.
- **Pareja** con menos de 8.000 € de rendimientos de trabajo y actividad: hasta **1.000 €** por aportar a su plan ([art. 51.7](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a51)).
- Cuenta lo **cargado antes del 31-12**; cada gestora tiene su fecha de corte (unos días antes). Lo que no se pueda reducir por falta de base o por el 30 % se arrastra 5 años; lo que pase del límite legal, no.
- **La otra cara:** difiere el impuesto (al rescatar tributa como trabajo) y el dinero queda inmovilizado (liquidez a los 10 años de cada aportación). No se mete dinero que se pueda necesitar.

## Inversiones ([art. 49](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a49), [art. 33.5](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a33), [art. 94](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a94))
- Ganancias y pérdidas de vender se compensan entre sí en el año; lo que sobre, hasta el 25 % de los intereses y dividendos; el resto, 4 años.
- **Pérdidas pendientes de 2022: último año para usarlas es 2026.** Si quedan, sacar ahora una ganancia del mismo tamaño sale a 0 € de impuesto (no hay regla de recompra para ganancias: se puede volver a comprar al día siguiente). Ahorro futuro ≈ 19 % de lo que se aprovecha.
- **Fondos de inversión:** para «sacar» una pérdida hay que **reembolsar** (vender); el **traspaso** no tributa y tampoco la saca.
- **Recompra:** la pérdida no cuenta si se compran valores homogéneos (los mismos) en los **2 meses** anteriores o posteriores (acciones y ETF que cotizan) o en el **año** anterior o posterior (fondos que no cotizan), mientras sigan en cartera. Si al vender no queda ninguno, la pérdida cuenta entera ([manual de la AEAT](https://sede.agenciatributaria.gob.es/Sede/ayuda/manuales-videos-folletos/manuales-practicos/irpf-2025/c11-ganancias-perdidas-patrimoniales/ganancias-perdidas-patrimoniales-que-no-bi/perdidas-patrimoniales-que-no-se-tales.html)). Las **aportaciones periódicas** cuentan como compras. Un fondo o ETF de otra gestora o de otro índice no es homogéneo.

## Vivienda
- **Eficiencia energética** ([DA 50](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764)): 20 % (base 5.000 €/año) si baja ≥ 7 % la demanda de calefacción y refrigeración; 40 % (base 7.500 €) si baja ≥ 30 % el consumo de energía primaria no renovable o llega a clase A o B; obras pagadas hasta el 31-12-2026 en la vivienda habitual (o alquilada). **Hace falta el certificado energético de antes y el de después, y el de después tiene que estar expedido antes del 1-1-2027**; la deducción va al año en que se expide. 60 % para obras del edificio (hasta 2027). Sin efectivo; se restan las subvenciones. Va a la cuota estatal. Cada propietario, por lo que pagó.
- ⚠️ **Deducción estatal por alquiler** (art. 68.6, [RDL 29/2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-20823), en vigor desde el 08-10-2026, convalidado el 12-11-2026): 10 % del alquiler si la **base imponible < 33.007,20 €** (base máx. 11.630 €, que baja desde 23.007,20), sin otra vivienda a menos de 50 km. **No está claro qué cantidades de 2026 cuentan**: márcala «a confirmar» y no la sumes.
- Hipoteca: solo el régimen transitorio (compras antes de 2013). Nada que hacer antes del 31-12.

## Familia, donativos y gastos
- **Donativos** ([Ley 49/2002 art. 19](https://www.boe.es/buscar/act.php?id=BOE-A-2002-25039#a19)): 80 % de los primeros 250 €; 40 % del resto (45 % si los dos años anteriores diste igual o más a la misma entidad); base máxima, el 10 % de la base liquidable. Solo entidades de la Ley 49/2002 que tengan tu NIF. Se reparte a medias entre la cuota estatal y la autonómica. Subir a 250 € es barato (cada 100 € más cuestan 20 €), pero **es un gasto nuevo**: siempre «posible», nunca «seguro».
- **Maternidad** ([art. 81](https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a81)): 1.200 € por hijo menor de 3 años (madre con alta en la Seguridad Social) + hasta 1.000 € por guardería o centro de educación infantil **autorizado**. Ya se aplica sola si se cumple: **no es un ahorro nuevo**. Lo único: comprobar que el centro está autorizado y presenta el modelo 233 con el NIF.
- Seguro de salud del autónomo: hasta 500 € por persona como gasto de la actividad.

## Deducciones de la comunidad
- 355 en la guía de la AEAT de 2025 (régimen común). Casi todas con límite de renta. El mapa está en `deducciones-autonomicas.md`; los importes se leen en la ley autonómica.
- Muchas son de gastos ya pagados (gimnasio, dentista, guardería…): no se hace nada antes del 31-12, pero **no salen en el borrador** y hay que pedir la factura y meterlas en abril. Van aparte, «en abril».

## Lo que no se propone
- Nada ilegal ni «en el límite»: ni cambiar de comunidad para pagar menos (art. 72), ni facturas que no son, ni gastos personales como gastos del negocio.
- Nada que la persona no pueda hacer de verdad antes del 31-12 (contratar algo que tarda semanas sin decirlo).

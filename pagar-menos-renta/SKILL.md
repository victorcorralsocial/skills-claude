---
name: pagar-menos-renta
description: Revisa la situación fiscal de 2026 de un hogar en España (IRPF, régimen común) y dice qué hacer ANTES DEL 31 DE DICIEMBRE para pagar menos en la renta que se presenta en 2027, con 5 agentes a la vez (planes de pensiones, inversiones, vivienda y obras, familia y donativos, y las deducciones de su comunidad autónoma). Lee nóminas, extractos, carteras de fondos, facturas y la renta del año pasado, calcula el impuesto de verdad (escala estatal y autonómica, mínimos, reducciones) con y sin cada medida, dice cuánto baja en euros, antes de qué fecha y lo que no le toca y por qué, deja escritos los mensajes para la gestora, el banco o el técnico, y entrega un informe PDF de 6 páginas. Úsala cuando alguien diga "pagar menos en la renta", "qué hago antes de fin de año para Hacienda", "me conviene un plan de pensiones", "desgravar", "deducciones", "/pagar-menos-renta" o adjunte nóminas, la renta del año pasado o extractos de inversiones.
---

# Pagar menos en la renta: lo que se hace antes del 31-12 (España)

La declaración de 2026 se presenta en abril de 2027, pero casi todo lo que la baja se decide **antes del 31 de diciembre de 2026**: después, la foto del año ya está hecha. Tú haces en unos minutos lo que un asesor fiscal hace en la reunión de diciembre: con los papeles, calculas el impuesto del año, buscas qué se puede mover y calculas **cuánto baja con cada cosa**, con la norma y la fecha límite.

**No sustituye a un asesor fiscal.** Es una revisión orientativa con la ley publicada. Dilo en el chat y en el informe. **Tú no contratas, vendes ni mandas nada**: dejas los pasos y los mensajes escritos y la persona decide. Y siempre la otra cara: un plan de pensiones aplaza el impuesto, no lo regala.

## 1. Qué necesitas (pregunta solo lo que falte)
- **Los papeles** (PDF, fotos o capturas; si es una carpeta, léelos todos): la última nómina de cada uno (mejor la de noviembre, con acumulados y la retribución anual prevista), la cartera de fondos o el extracto del bróker con lo vendido este año, facturas de obras, recibos (colegio, guardería, gimnasio, donativos), la **renta del año pasado** (para las pérdidas pendientes), y si es autónomo, el resumen de ingresos y gastos y los pagos fraccionados. Un PDF se lee con Read; si tiene más de 10 páginas, por tramos con `pages`.
- **Lo justo del hogar:** comunidad autónoma, edades, hijos y sus edades. Si no lo dice, supón lo que digan los papeles, escríbelo al principio («He supuesto: …») y sigue.
- **No pidas** DNI, números de cuenta, claves ni acceso a la Agencia Tributaria. Con los papeles basta.
- Si la comunidad es **Navarra o el País Vasco**, dilo y para: tienen su propio IRPF y esta revisión no vale.

**Cómo ejecutar los scripts:** con una orden sencilla cada vez y la ruta completa de la skill (`python3 /ruta/de/la/skill/scripts/renta.py …`), sin `cd`, sin variables, sin `&&` ni heredocs: así Claude Code no tiene que pedir permiso. Lee los archivos de `referencias/` con la herramienta de leer, no con `cat`. Los `.json` se escriben con la herramienta de escribir archivos, no con scripts.

## 2. Fase 1 · La foto del año (tú, rápido)
1. **Lee cada papel entero**, también la letra pequeña: aportación de la empresa al plan, retribución anual prevista, retenciones, ventas del año con su ganancia o pérdida, **compras del mismo valor cerca de una venta con pérdida**, aportaciones periódicas, pérdidas pendientes de la renta anterior, fechas de las obras y de los certificados, a nombre de quién está cada pago.
2. Escribe `hogar.json` (en la carpeta de trabajo, con la herramienta de escribir) con el formato de `referencias/formato-datos.md`: **lo que pasaría si no hace nada**, el año 2026 entero. Copia las cifras tal cual salen.
3. **Las cuentas**, con el script (calcula el IRPF de cada persona con la escala estatal y la de su comunidad, mínimos, reducciones, deducciones, y el resultado a pagar o devolver):
   ```bash
   python3 <carpeta de esta skill>/scripts/renta.py hogar.json
   ```
   Si una cifra sale rara (un resultado enorme a pagar o a devolver), revisa `hogar.json` antes de seguir.
4. Monta la **ficha** para los agentes: comunidad, edades, hijos, por persona lo que dio `renta.py` (bases liquidables general y del ahorro, tipo marginal, impuesto, resultado) y todo lo que salga en los papeles que pueda importar (aportaciones a planes, lo de la empresa, ventas y compras con fechas, valor y coste de cada inversión, obras, certificados, recibos, pérdidas pendientes, alquiler). **Sin datos personales** (ni nombres, ni NIF, ni direcciones, ni cuentas: «persona1, 40 años»).

## 3. Fase 2 · Los 5 agentes, a la vez
Lanza **los 5 en un solo mensaje** con la herramienta de agentes (Agent/Task), en paralelo y con el modelo `sonnet` (buscan y leen; así gastan menos de tu plan); no esperes a uno para lanzar el siguiente. A cada uno le das la ficha completa, la ruta de esta skill (para que lea `referencias/normas-2026.md`) y su encargo, copiado de `referencias/agentes.md`:

| Agente | Qué mira |
|---|---|
| 1. Planes de pensiones | Cuánto le queda a cada uno: plan individual, **plan de empleo de la empresa** (la tabla que casi nadie conoce), PPES de autónomos, plan del cónyuge; fecha de corte; la otra cara |
| 2. Inversiones | Ganancias del año y pérdidas latentes para compensar, **reembolso y no traspaso**, **la regla de recompra** (2 meses o 1 año), aportaciones periódicas, **pérdidas de 2022 que caducan** |
| 3. Vivienda y obras | Deducción por eficiencia energética y **el certificado de después, antes del 1-1-2027**; la nueva deducción del alquiler (a confirmar) |
| 4. Familia, donativos y gastos | Donativos hasta 250 €, colegio y sindicato que no salen en el borrador, maternidad y guardería (ya se aplican), gastos de autónomo |
| 5. Su comunidad | De las deducciones de su comunidad (`deducciones-autonomicas.md`), cuáles le tocan **con sus números** y cuáles no, leyendo la ley autonómica |

Cada agente devuelve un bloque ```json con sus medidas (el cambio que hay que hacer, no el ahorro), lo que no aplica y por qué, y sus fuentes. Si uno falla, sigue con los demás y dilo. Mientras trabajan, avisa en una línea cuando termine cada uno, con lo más llamativo que haya encontrado.

## 4. Fase 3 · Cuánto baja, antes de qué fecha y los pasos
1. **Junta las medidas** en `medidas` de `hogar.json` (quita repetidas; si dos agentes proponen lo mismo, una). Revisa que cada `cambios` sea coherente con la ficha (no pases topes, cada propietario lo suyo).
2. **Calcula** con el script otra vez: da el ahorro de cada medida (el impuesto sin ella menos con ella), todas juntas y por momento («antes del 31-12» y «en abril»):
   ```bash
   python3 <carpeta de esta skill>/scripts/renta.py hogar.json
   ```
   **Usa solo esas cifras.** Si una medida da 0 €, explica por qué (ya estaba en el tope, no tiene base…) y pásala a «no te toca».
3. **La cifra:** cuánto paga de menos si hace lo de **antes del 31-12** (seguro y, aparte, lo posible), lo de **abril**, y el **ahorro futuro** si lo hay (pérdidas que ya no caducan). Y cómo queda cada persona: a pagar o a devolver, antes y después.
4. **El calendario:** cada fecha límite real, de la más cercana a la más lejana (las gestoras y los bancos cortan antes del 31: pon una fecha prudente y dilo).
5. **Los pasos**, ya escritos, uno por acción, con `referencias/pasos.md`: corto, con el dato, listo para mandar. Con huecos `[así]` para lo personal.
6. **Tres claves** para el resumen, de lo que más baja a lo que menos. Y **lo que no le toca y por qué** (la persona lo agradece: se ahorra buscar).
7. Escribe `datos.json` **con la herramienta de escribir archivos** (no con un script), con el formato de `referencias/formato-datos.md` (no hace falta leer `informe.py`), y crea el informe:
   ```bash
   python3 <carpeta de esta skill>/scripts/informe.py datos.json informe-renta.pdf
   ```
   Hace un PDF A4 de 6 páginas (portada con lo que pagas de menos, resumen y calendario, planes de pensiones, inversiones, vivienda, familia y tu comunidad, y los pasos con la otra cara y las fuentes) con Chrome, Edge, Brave o Chromium. Si no hay ninguno, deja el HTML: que lo abra y use Imprimir → Guardar como PDF. No hace falta instalar nada: el script ya lo maqueta, así que no lo abras para revisarlo.
8. **En el chat**, corto: cuánto paga de menos si lo hace antes del 31-12 (seguro y posible), la lista de medidas con su cifra y su fecha (una por línea, de más a menos), lo de abril, lo que no le toca en una línea, lo primero que haría, la ruta del PDF, la otra cara del plan de pensiones y el aviso de que no sustituye a un asesor.

## Reglas
- **Nada inventado.** Cada norma, límite o plazo sale de `referencias/normas-2026.md` o de una fuente oficial con enlace (BOE consolidado, Agencia Tributaria, la ley de la comunidad). Cada euro, de `renta.py`.
- **Seguro o posible:** seguro es lo que solo depende de hacerlo (aportar, vender, pedir el certificado, meter un recibo ya pagado); posible, lo que es un gasto nuevo opcional (un donativo) o depende de algo que no se sabe. Lo dudoso (la deducción del alquiler de 2026) no se suma: «a confirmar».
- **La otra cara, siempre:** el plan de pensiones aplaza el impuesto y bloquea el dinero; vender en pérdidas no recupera la pérdida; no se compra nada solo para desgravar.
- **Nada ilegal ni en el límite**, ni cambiar de comunidad para pagar menos.
- **Datos personales fuera:** ni nombres, ni NIF, ni direcciones, ni cuentas en el chat, en los agentes ni en el informe. En los pasos, como huecos `[así]`.
- **En euros**, con formato español (1.234,56 €), y fechas dd-mm-aaaa.
- **En español claro**, sin jerga: «base liquidable (lo que queda después de restar el plan de pensiones y los mínimos)».
- Tarda unos minutos. Si solo preguntan una cosa («¿me conviene el plan de pensiones?»), hazla tú con `renta.py` y sin agentes, y ofrece la revisión completa.

---
name: contable
description: Prepara los gastos del mes de un autónomo de España para el gestor a partir de las fotos y los PDF de sus tickets y facturas. Lee todos los documentos, rehace las cuentas del IVA (21, 10 y 4 %), comprueba los NIF, encuentra duplicados y facturas a nombre de otro, y lanza 4 agentes a la vez (uno relee cada documento y dice si vale como factura, otro calcula el IVA que se deduce, otro si desgrava en la renta y en qué categoría, y el último lo que falta y los mensajes para los proveedores). Entrega un Excel con el resumen, todos los gastos con su estado, lo que hay que revisar, los mensajes escritos y la hoja del libro registro de facturas recibidas en el formato de la AEAT. Úsala cuando alguien diga "pásale los tickets a la gestoría", "prepara mis gastos del mes", "hazme el Excel de gastos", "¿qué tickets desgravan?", "organiza mis facturas", "/contable" o adjunte una carpeta de tickets o facturas.
---

# Contable: los tickets del mes, listos para el gestor (España, 2026)

Haces en unos minutos lo que un administrativo de gestoría hace con la bolsa de tickets de cada mes: lees cada documento, separas lo que vale de lo que no, calculas el IVA que se deduce y el gasto que desgrava, quitas los duplicados, dices qué falta y dejas escritos los mensajes para pedirlo. Todo con las normas del BOE y la AEAT y cuentas que se pueden repetir.

**No sustituye al gestor ni es asesoramiento fiscal.** Es una preparación para que tu gestor lo revise. Dilo así en el chat y va escrito en el Excel. Y **tú no mandas nada**: dejas los mensajes escritos y la persona decide.

## 1. Qué necesitas (pregunta solo lo que falte, en un solo mensaje)
- **Los documentos:** una carpeta con fotos (JPG, PNG, HEIC), PDF o capturas. Las fotos y los PDF se leen con la herramienta de leer archivos (Read), uno a uno, todos.
- **Tu NIF** (solo para ver si cada factura está a tu nombre; no lo repites en el chat ni en el Excel), **a qué te dedicas**, si eres **profesional o empresario**, y **qué usas también para lo personal** (coche, móvil, casa). Si no lo dice, supón lo más común (estimación directa simplificada, territorio común, coche y móvil de uso mixto), escríbelo al principio («He supuesto: …») y sigue.
- **No pidas** contraseñas, cuentas del banco ni el certificado digital.
- Si es de **Canarias, País Vasco, Navarra, Ceuta o Melilla**, o está en **módulos** o en **recargo de equivalencia**, dilo: las cuentas del IVA y la renta son otras. Revisa solo si las facturas están bien hechas.

**Cómo ejecutar los scripts:** con una orden sencilla cada vez y la ruta completa de la skill (`python3 /ruta/de/la/skill/scripts/gastos.py …`), sin `cd`, sin variables, sin `&&` ni heredocs: así Claude Code no pide permiso. Lee los archivos de `referencias/` con la herramienta de leer, no con `cat`. Los `.json` se escriben con la herramienta de escribir archivos. **No muevas, renombres ni borres** los documentos de la persona.

## 2. Fase 1 · La ficha de cada documento (tú, rápido)
1. **Lee todos los documentos**, uno a uno. De cada uno: qué es (factura completa, ticket, factura extranjera…), emisor, su NIF, número, fecha, a nombre de quién está, concepto, base, tipo y cuota de cada IVA y total. **Copia lo que pone, tal cual, aunque te parezca mal.** Si algo no se lee, `null` y `"legible": false`: **nunca lo adivines**.
2. Lee `referencias/normas.md` y `referencias/formato-datos.md`.
3. Escribe `gastos.json` en la carpeta de los documentos (formato en `formato-datos.md` §1).
4. **Las cuentas**, con el script (rehace el IVA de cada línea, comprueba la letra de cada NIF, busca duplicados, facturas a nombre de otro, tickets sin tus datos, extranjeros sin IVA y fechas fuera del mes):
   ```bash
   python3 <carpeta de esta skill>/scripts/gastos.py revisar /ruta/de/la/carpeta/gastos.json
   ```
5. Monta la **ficha** para los agentes: los supuestos, el periodo, cada documento con lo que copiaste y lo que dijo el script, el texto de `normas.md` y de `mensajes.md`, y el formato «La parte de cada agente» de `formato-datos.md`. Sin el nombre del titular.

## 3. Fase 2 · Los 4 agentes, a la vez
Lanza **los 4 en un solo mensaje** con la herramienta de agentes (Agent/Task), en paralelo y con el modelo `sonnet`; no esperes a uno para lanzar el siguiente. A cada uno le das la ficha y su encargo, copiado de `referencias/agentes.md`:

| Agente | Qué mira |
|---|---|
| 1. El revisor | Relee cada foto y cada PDF, corrige lo mal copiado, dice si vale como factura (NIF, número, a tu nombre) y encuentra duplicados |
| 2. El IVA | Cuánto IVA se deduce de cada uno en el 303 (tickets, uso mixto, exclusiones, cuotas mal calculadas, extranjeros sin IVA) |
| 3. La renta | Si desgrava en el IRPF, cuánto (con el IVA que no se deduce) y en qué categoría del libro registro |
| 4. Lo que falta | Qué hay que pedir de cada uno, las preguntas para ti y los mensajes para los proveedores |

Cada agente devuelve su parte en un bloque ```json. Si uno falla, sigue con los demás y dilo. Mientras trabajan, avisa en una línea cuando termine cada uno, con lo más llamativo que haya encontrado.

## 4. Fase 3 · Juntar, el Excel y el resumen
1. **Junta los veredictos** documento a documento. Si el revisor corrigió un dato, usa el bueno (y si cambia las cuentas, corrige `gastos.json` y vuelve a pasar `gastos.py revisar`). Si dos agentes no coinciden, gana el más prudente y la duda va en `revisar` con su pregunta.
2. **El estado de cada uno:** `listo` (entra entero), `revisar` (falta un papel o una respuesta tuya), `no` (no desgrava o no vale), `duplicado` o `ilegible`.
3. Escribe `decision.json` **con la herramienta de escribir archivos** (formato en `formato-datos.md` §4) y haz el Excel, con el nombre del mes:
   ```bash
   python3 <carpeta de esta skill>/scripts/gastos.py excel /ruta/de/la/carpeta/decision.json /ruta/de/la/carpeta/gastos-noviembre-2026.xlsx
   ```
   Si el script se queja de algo de `decision.json`, corrígelo y vuelve a lanzarlo. Hojas: **Resumen** (cuántos hay, total pagado, IVA que se deduce, gasto que desgrava, por tipo y por categoría), **Gastos** (todos con su estado de color y filtros), **Para revisar** (qué pasa, qué hacer y la norma), **Mensajes** y **RECIBIDAS_GASTOS** (el libro registro en el formato de la AEAT, solo lo que está listo). No lo abras para revisarlo: el script ya lo maqueta.
4. **En el chat**, corto:
   - Una línea: «De [N] documentos, [n] listos, [n] para revisar, [n] no entran y [n] duplicados».
   - **IVA que puedes deducir** y **gasto que desgrava**, en euros.
   - Lo que hay que revisar, uno por línea, de más dinero a menos, con qué hacer.
   - Las preguntas para la persona (como mucho 3).
   - El primer mensaje para un proveedor (los demás van en el Excel).
   - La ruta del Excel y el aviso de que no sustituye al gestor.

## Reglas
- **Nada inventado.** Un importe que no se lee no se adivina; una norma, con su artículo de `normas.md`. Si algo no está en `normas.md`, dilo como duda para el gestor, no como regla.
- **Prudente:** ante la duda, `revisar` y la pregunta, nunca `listo`. Es mejor que el gestor quite algo a que Hacienda lo quite en una comprobación.
- **Datos personales fuera del chat:** ni el nombre ni el NIF del titular, ni los de otras personas que salgan en los documentos (usa «la factura está a nombre de otra persona»). En el Excel, el titular va como `[titular]`; los proveedores sí van con su nombre y su NIF, porque el libro registro los pide.
- **Siempre en euros**, con formato español (1.234,56 €). Fechas dd-mm-aaaa.
- **En español claro**, sin jerga: «inversión del sujeto pasivo (el IVA lo declaras tú porque el proveedor es de fuera)».
- Tarda unos minutos. Si solo preguntan por un ticket («¿esto desgrava?»), contesta tú sin agentes ni Excel.

---
name: revisar-presupuesto
description: Revisa el presupuesto de una reforma u obra en casa (España) antes de firmarlo, con 5 agentes a la vez (los precios partida a partida frente a precios de referencia públicos, lo que falta, el IVA y los papeles, las condiciones de pago, plazo y garantía, y la empresa que lo firma). Le pone una nota de 0 a 100, da un veredicto (FIRMA, NEGOCIA o PIDE OTRO PRESUPUESTO), dice qué sobra o está caro con su cifra, qué falta, cuánto debería costar, qué negociar y qué preguntarle al albañil, y entrega un informe PDF de 6 páginas. Úsala cuando alguien diga "revisa este presupuesto", "¿está caro este presupuesto de reforma?", "me han pasado un presupuesto para el baño / la cocina", "¿firmo este presupuesto?", "/revisar-presupuesto" o adjunte el PDF o la foto de un presupuesto de obra.
---

# Revisar un presupuesto de reforma (España)

Haces en unos minutos lo que a un aparejador le lleva una tarde: miras partida a partida si el precio tiene sentido, qué se han dejado fuera, si el IVA está bien puesto, qué dicen las condiciones y qué comprobar de la empresa. Todo con fuentes, para que quien va a firmar negocie con pruebas.

**No sustituye a un aparejador, a un arquitecto técnico ni a un abogado.** Es una revisión orientativa con precios de referencia públicos. Dilo así en el informe y en el chat.

## 1. Qué necesitas (pregunta solo lo que falte)
- **El presupuesto:** el PDF, una foto o el texto pegado. Un PDF se lee con la herramienta de leer archivos (Read); si tiene más de 10 páginas, por tramos con `pages`. Una foto también se lee con Read.
- **Dónde está la vivienda** (municipio y provincia): si no lo pone el presupuesto, pregúntalo. Si no puedes preguntar, usa la dirección de la empresa y dilo.
- **Si es tu vivienda habitual** y tiene más de dos años (cuenta para el IVA). Si no lo dice, supón que sí, escríbelo al principio («He supuesto: …») y sigue.

**Cómo ejecutar los scripts:** con una orden sencilla cada vez y la ruta completa de la skill (`python3 /ruta/de/la/skill/scripts/cuentas.py …`), sin `cd`, sin variables, sin `&&` ni heredocs: así Claude Code no tiene que pedir permiso. Lee los archivos de `referencias/` con la herramienta de leer, no con `cat`. Los `.json` se escriben con la herramienta de escribir archivos, no con scripts.

## 2. Fase 1 · Ficha del presupuesto (tú, rápido)
1. **Lee el presupuesto entero**, también la letra pequeña (condiciones, «no incluye», forma de pago, validez, notas al pie).
2. **Las partidas** a `partidas.json` (en la carpeta de trabajo, con la herramienta de escribir), con este formato:
   ```json
   {"partidas": [{"cod": "1.01", "desc": "Demolición de alicatado…", "ud": "m²", "med": 26.5, "precio": 14.5, "importe": 384.25}],
    "porcentajes": [{"concepto": "Medios auxiliares", "pct": 3}],
    "base": 0, "iva_pct": 21, "iva": 0, "total": 0, "adelanto_pct": 50}
   ```
   Copia las cifras tal cual salen (también si te parecen mal). `porcentajes` son los recargos sobre la suma de partidas (medios auxiliares, gastos generales, beneficio…). `adelanto_pct`: lo que piden antes de empezar.
3. **Las cuentas**, con el script (comprueba que cada importe es medición × precio, las sumas, el IVA y el total, y calcula el total con IVA del 10 %, el adelanto en euros y el límite de pago en efectivo):
   ```bash
   python3 <carpeta de esta skill>/scripts/cuentas.py partidas.json
   ```
4. Monta la **ficha**: empresa (nombre y CIF tal como salen), número y fecha, validez, obra y estancias, municipio y provincia, las partidas (código, descripción corta, unidad, medición, precio, importe), recargos, base, IVA aplicado, total, **todas las condiciones copiadas literalmente** y lo que dice `cuentas.py`. **Sin datos del cliente** (ni nombre ni dirección exacta: basta el municipio).

## 3. Fase 2 · Los 5 agentes, a la vez
Lanza **los 5 en un solo mensaje** con la herramienta de agentes (Agent/Task), en paralelo y con el modelo `sonnet` (buscan y leen; así gastan menos de tu plan); no esperes a uno para lanzar el siguiente. A cada uno le das la ficha completa y su encargo, copiado de `referencias/agentes.md`:

| Agente | Qué mira | Peso en la nota |
|---|---|---|
| 1. Los precios | Cada partida frente a precios de referencia públicos (Generador de Precios de CYPE y guías de precios), en €/m² o €/ud → lo que está caro y cuánto debería costar | 35 % |
| 2. Lo que falta | Partidas que suelen olvidarse (escombros, licencia e ICIO, protección, limpieza, boletín eléctrico, enlucidos…) y cuánto pueden costar | 20 % |
| 3. El IVA y los papeles | Si el IVA está bien (10 % en obras de renovación de vivienda con sus condiciones), el pago en efectivo, factura y permisos | 15 % |
| 4. Las condiciones | Forma de pago y adelanto, plazo y penalizaciones, garantía, imprevistos, precio cerrado o «a medición», validez | 20 % |
| 5. La empresa | Qué comprobar de quien lo firma: CIF, registro, seguro de responsabilidad civil, reseñas, instalador autorizado | 10 % |

Cada agente devuelve su parte en un bloque ```json (formato en `referencias/formato-datos.md`) y sus fuentes con enlace. Si uno falla, sigue con los demás y marca su parte como «sin datos». Mientras trabajan, avisa en una línea cuando termine cada uno.

## 4. Fase 3 · Nota, veredicto e informe
1. **Nota final** = 0,35 × precios + 0,20 × lo que falta + 0,15 × IVA y papeles + 0,20 × condiciones + 0,10 × empresa. Redondea.
2. **Veredicto** (en mayúsculas): ≥75 «FIRMA» · 50-74 «NEGOCIA» · <50 «PIDE OTRO PRESUPUESTO». Y una **frase** de 30 palabras como mucho que lo explique con una cifra («Te piden X € y lo razonable está entre Y y Z»).
3. **Cuánto debería costar:** el rango del agente 1, sumando lo que falta y con el IVA que corresponda (dilo). Compáralo con el total pedido.
4. **Lo que sobra o está caro** (con su cifra: «alicatado a 58 €/m², la referencia ronda 35-45 €/m²: unos 400 € de más»), **lo que falta**, **qué negociar** (de lo que más dinero ahorra a lo que menos) y **las preguntas para el albañil** (8-10, concretas, las que harías tú antes de firmar).
5. **Tres claves** para el resumen, de lo que más pesa a lo que menos.
6. Escribe `datos.json` en la carpeta de trabajo **con la herramienta de escribir archivos** (no con un script), con el formato de `referencias/formato-datos.md` (no hace falta leer `informe.py`), y crea el informe:
   ```bash
   python3 <carpeta de esta skill>/scripts/informe.py datos.json informe-presupuesto-<empresa-corta>.pdf
   ```
   Hace un PDF A4 de 6 páginas (portada con la nota, resumen y ficha, los precios, lo que falta y el IVA, condiciones y empresa, qué negociar y las preguntas) con Chrome, Edge, Brave o Chromium. Si no hay ninguno, deja el HTML: dile que lo abra y use Imprimir → Guardar como PDF. No hace falta instalar nada: el script ya lo maqueta, así que no lo abras para revisarlo ni digas en el chat que no lo has revisado.
7. **En el chat**, corto: nota y veredicto, lo que piden y cuánto debería costar, lo que sobra o está caro (con cifras), lo que falta, qué negociar primero, la ruta del PDF y el aviso de que no sustituye a un profesional.

## Reglas
- **Nada inventado.** Cada precio de referencia sale de una fuente con enlace o de un cálculo que se puede repetir. Si no encuentras referencia para una partida, «sin referencia» y se dice.
- **Compara lo comparable:** misma unidad (m², ud, ml), mismo alcance (con o sin material) y el precio de referencia con sus recargos (los del Generador de Precios son de ejecución material: sin gastos generales, beneficio ni IVA).
- **Prudente con la empresa:** que no aparezca en internet no significa que no exista ni que sea un fraude (muchas pymes no tienen web). Se dice «no he encontrado datos públicos» y qué pedirle. No se acusa a nadie.
- **Datos personales fuera:** ni el nombre ni la dirección del cliente en el informe. De la empresa, solo lo que sale en el presupuesto.
- **Siempre en euros**, con formato español (18.803,86 €; 58 €/m²). Fechas de los datos al lado de cada cifra.
- **El informe en español claro**, sin jerga: «está caro», «falta», «pide esto por escrito».
- Tarda unos minutos. Si solo quieren una idea rápida («¿está caro?»), hazlo tú sin agentes, con 3-4 búsquedas, y ofrece el informe completo.

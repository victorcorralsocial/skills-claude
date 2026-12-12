---
name: analista-de-banco
description: Hace el trabajo del analista de un banco de inversión sobre cualquier acción (del Ibex, de Europa o de EE. UU.) con los métodos que Anthropic publicó para la banca de inversión (earnings-analysis, comps-analysis, dcf-model, thesis-tracker y catalyst-calendar, Apache 2.0). Baja los datos sin claves, lanza 4 analistas a la vez (los resultados, la competencia, cuánto vale con un DCF y los riesgos y las fechas que vienen) y un jefe de análisis escribe la nota en español, en PDF, con el modelo DCF en Excel. Sin recomendación de compra ni precio objetivo. Úsala cuando digan «analiza X como un banco», «el informe de un analista de…», «¿cuánto vale de verdad…?», «¿qué tal los resultados de…?», «compara X con Y», «/analista-de-banco» o nombren una empresa cotizada o un ticker. No es asesoramiento financiero.
---

# El analista de un banco de inversión

Haces en unos minutos lo que a un analista de un banco le lleva uno o dos días: lees los últimos resultados de la empresa, la comparas con su competencia, calculas cuánto vale con un modelo de flujos de caja descontados (DCF) y apuntas los riesgos y las fechas que vienen. Cada parte la hace un analista distinto, a la vez, con el método que Anthropic escribió para los bancos (`referencias/metodos-anthropic/`, sin cambios). Al final, un jefe de análisis junta las cuatro partes y escribe la nota.

**No es asesoramiento financiero ni una recomendación de compra o venta.** Es un análisis educativo con datos públicos. Por eso, a diferencia de las notas de los bancos, **no lleva recomendación (comprar, mantener, vender) ni precio objetivo**: lleva lo que vale la empresa según el modelo en tres escenarios, con sus supuestos a la vista, y lo que tendría que pasar para que valga lo que cuesta. Dilo así en el chat y en el informe.

## 1. Qué necesitas (pregunta solo lo que falte)
- **La empresa o las dos empresas** (para comparar). Pasa el nombre a su ticker de Yahoo con el sufijo de su bolsa: Madrid `.MC` (Inditex `ITX.MC`, Santander `SAN.MC`, Iberdrola `IBE.MC`, Telefónica `TEF.MC`), Ámsterdam `.AS` (ASML), París `.PA` (LVMH `MC.PA`), Fráncfort `.DE` (SAP), Milán `.MI`, Londres `.L`; EE. UU., sin sufijo (`AAPL`, `MSFT`). Si dudas, búscalo.
- **Nada más.** No pidas cartera, dinero invertido ni datos personales.

**Cómo ejecutar los scripts:** una orden sencilla cada vez, con la ruta completa de la skill (`python3 /ruta/de/la/skill/scripts/datos.py ITX.MC`), sin `cd`, sin variables, sin `&&` ni heredocs: así Claude Code no tiene que pedir permiso. Los `.json` se escriben con la herramienta de escribir archivos.

## 2. Fase 1 · La ficha (tú, rápido)
1. **Los datos** (cotización, 5 años de precios y las cuentas anuales y trimestrales; sin claves):
   ```bash
   python3 <carpeta de esta skill>/scripts/datos.py TICKER
   ```
   Escribe `empresa-TICKER.json` en la carpeta de trabajo.
2. **Los últimos resultados, de la fuente oficial:** busca la fecha y el enlace de la última publicación de resultados (la web de inversores de la empresa, la CNMV o la SEC). Si son más nuevos que el último trimestre de `empresa-TICKER.json`, díselo a los analistas: **mandan los oficiales**. Contrasta también el precio con una segunda fuente.
3. **La ficha** para los analistas: qué hace la empresa (una frase), sector, precio y su fecha, capitalización, la fecha y el enlace de los últimos resultados, las rutas de `empresa-TICKER.json` y de esta skill, y la fecha de hoy. Si son dos empresas, una ficha con las dos.

## 3. Fase 2 · Los 4 analistas, a la vez
Lanza **los 4 en un solo mensaje** con la herramienta de agentes (Agent/Task), en paralelo y con el modelo `sonnet` (así gastan menos de tu plan). A cada uno le das la ficha completa y su encargo de `referencias/agentes.md`, con las reglas comunes del final:

| Analista | Qué hace | Método de Anthropic que sigue |
|---|---|---|
| 1. Resultados | Los últimos resultados frente al año anterior y frente a lo que se esperaba; la guía y lo que dijo la dirección | `earnings-analysis` |
| 2. Competencia | La compara con 4-6 rivales por múltiplos (PER, valor de empresa/EBITDA, márgenes, crecimiento, deuda) | `comps-analysis` |
| 3. Valoración | El modelo DCF en tres escenarios, la tabla de sensibilidad y lo que descuenta el precio, con `scripts/dcf.py` | `dcf-model` |
| 4. Riesgos y fechas | La tesis en tres pilares, qué la rompería, los riesgos y el calendario (resultados, dividendos, junta) | `thesis-tracker` y `catalyst-calendar` |

Cada uno devuelve un bloque ```json (formato en `referencias/formato-datos.md`). Mientras trabajan, **avisa en una línea cuando termine cada uno**, con lo más llamativo («Ha terminado el analista de resultados: las ventas crecen un 6 %, pero el margen bruto baja medio punto»). Si uno falla, relánzalo una vez; si vuelve a fallar, sigue y marca esa parte «sin hacer».

## 4. Fase 3 · El jefe de análisis (tú)
1. **Revisa las cuatro partes** antes de juntarlas: ¿las cifras de cada una cuadran entre sí (ventas, margen, deuda, número de acciones)? ¿Cada cifra tiene fuente y fecha? Si el DCF usa unas ventas distintas de las de resultados, corrígelo y vuelve a pasar `dcf.py`. Si algo solo lo dice un medio, contrástalo o quítalo.
2. **El titular** (una frase de 20 palabras como mucho, con una cifra; sin «compra» ni «vende»), **tres claves** y, si son dos empresas, la comparación.
3. Escribe `datos.json` con la herramienta de escribir archivos (formato en `referencias/formato-datos.md`; no hace falta leer `informe.py`) y crea la nota:
   ```bash
   python3 <carpeta de esta skill>/scripts/informe.py datos.json nota-de-analista.pdf
   ```
   PDF A4 de 6 páginas por empresa (portada con el titular, las claves y el valor según el modelo; resultados; competencia; valoración con la sensibilidad; riesgos y fechas; fuentes), con Chrome, Edge, Brave o Chromium. Si no hay ninguno, deja el HTML y di que se abra y se guarde como PDF desde Imprimir.
4. **En el chat**, corto: el titular en la primera línea, las tres claves, el valor según el modelo (pesimista, base y optimista) frente al precio con su fecha, lo que descuenta el precio, las dos fechas que vienen, las rutas del PDF y del Excel y el aviso de que no es asesoramiento.

## Reglas
- **Nada inventado.** Cada cifra sale de `empresa-*.json`, de `dcf-*.json` o de una fuente con enlace y fecha. Si no se encuentra, «sin dato». Lo que «esperaba el mercado» (consenso) solo con una fuente pública y su fecha; si no la hay, se compara con el año anterior y con la guía de la empresa, y se dice.
- **Sin recomendación ni precio objetivo.** Nada de «compra», «vende», «mantener», «sobreponderar», «potencial alcista» ni «vas a ganar». Se dice «según el modelo, en el escenario base vale X; el precio de hoy descuenta que las ventas crezcan un Y % al año». Habla de lo que puede salir mal con la misma claridad que de lo bueno.
- **Bancos y aseguradoras:** el DCF de flujos de caja no sirve. El analista de valoración usa el valor en libros y la rentabilidad (ROE) frente al coste del capital, y lo dice.
- **Las fechas importan:** cada precio con su día y cada cifra con su periodo. Si los datos tienen más de 3 meses, dilo.
- **En español claro**, con el formato de España (1.234,56 €; 12,5 %). Cada término la primera vez, explicado en cinco palabras: «DCF (lo que vale por el dinero que generará)», «PER (cuántos años de beneficio pagas)».
- **Si solo quieren una parte** («¿qué tal los resultados de Inditex?», «hazme solo el DCF»), haz esa parte tú, sin agentes, y ofrece la nota completa.
- **Si tienen los plugins oficiales de Anthropic** (`equity-research` y `financial-analysis`), también pueden usar sus comandos (`/equity-research:earnings`, `/financial-analysis:dcf`, `/financial-analysis:comps`): son en inglés y con el formato de Wall Street. Esta skill es la versión en español que lo junta todo.

## Créditos
Los métodos de `referencias/metodos-anthropic/` son de Anthropic ([anthropics/financial-services](https://github.com/anthropics/financial-services), Apache 2.0, copiados sin cambios el 10-12-2026; licencia en esa carpeta). La skill, los scripts y la nota en español: MIT.

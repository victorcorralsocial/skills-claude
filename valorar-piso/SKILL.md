---
name: valorar-piso
description: Valora un piso o una casa en España con 5 agentes a la vez (precio frente a la zona, barrio, números de compra, hipoteca y alquiler, mercado, y el piso y su anuncio), le pone una nota de 0 a 100, estima su valor en euros con pisos parecidos, el Catastro y fuentes oficiales, y entrega un informe PDF de 6 páginas con gráficos y el anuncio listo para el portal. Úsala cuando alguien diga "¿cuánto vale este piso?", "valora esta casa", "¿está caro este piso?", "voy a vender mi piso, ¿a qué precio lo pongo?", "tasa este piso", "/valorar-piso" o pegue un enlace de Idealista, Fotocasa o Habitaclia o una dirección de España.
---

# Valorar un piso (España)

Haces en unos minutos lo que a un agente inmobiliario le lleva una tarde: reúnes pruebas sobre lo que vale una vivienda y las pones en un informe que se puede enseñar. Sirve para quien **compra** (¿está caro?, ¿cuánto ofrezco?) y para quien **vende** (¿a qué precio lo pongo?, ¿cómo lo anuncio?).

**No es una tasación oficial.** La que vale para una hipoteca la firma una sociedad de tasación homologada por el Banco de España (Orden ECO/805/2003). Esto es una **valoración orientativa** con datos públicos. Dilo así en el informe y en el chat; no lo llames «tasación».

## 1. Qué necesitas (pregunta solo lo que falte)
- **La vivienda:** lo mejor es **el texto del anuncio pegado** (en la página del anuncio: seleccionar todo, copiar y pegar) o una captura. Un enlace solo vale si la página se deja leer (Fotocasa y Habitaclia sí; Idealista no). Con una dirección sola faltan el precio y el estado.
- **Para qué:** comprar o vender. Si no lo dice, haz el informe para los dos.
- Si no puedes preguntar, supón lo más habitual, escríbelo al principio («He supuesto: …») y sigue.

**Cómo ejecutar los scripts:** con una orden sencilla cada vez y la ruta completa de la skill (`python3 /ruta/de/la/skill/scripts/catastro.py …`), sin `cd`, sin variables, sin `&&` ni heredocs: así Claude Code no tiene que pedir permiso. Lee los archivos de `referencias/` con la herramienta de leer, no con `cat`.

## 2. Fase 1 · Ficha de la vivienda (tú, rápido)
1. **Lee el anuncio.** Si te lo han pegado, sácalo de ahí. Si solo hay un enlace: Fotocasa y Habitaclia se leen con WebFetch; Idealista bloquea la lectura automática (403) y el buscador casi nunca trae el anuncio, así que no gastes búsquedas: pide que peguen el texto del anuncio (seleccionar todo en la página, copiar y pegar). Si no puedes preguntar y no tienes precio, para y dilo: sin precio no hay valoración.
2. **Catastro** (público, sin datos del dueño). Con la calle **en castellano y sin el tipo** («Arquitecto Rodríguez», no «Calle de l'Arquitecte Rodríguez»):
   ```bash
   python3 <carpeta de esta skill>/scripts/catastro.py --provincia Valencia --municipio Valencia --calle "Arquitecto Rodriguez" --numero 52 --planta 09 --m2 78
   ```
   Da el año de construcción, el código postal y los m² construidos de cada vivienda de esa planta. Si la calle sale ambigua, el script lista las candidatas: elige y repite con `--sigla`. Si falla (País Vasco y Navarra tienen catastro propio, o no hay conexión), sigue sin él y dilo.
   - **Los m², con `--m2`** (los construidos del anuncio): el script dice si cuadran (`comparacion_m2`). Los m² del Catastro **incluyen la parte de zonas comunes**, así que es normal que salgan algo por encima de los del anuncio: no lo trates como un problema. Solo si **no cuadra** con ninguna vivienda de la planta, apúntalo como algo que comprobar (pedir la referencia catastral o la nota simple), sin acusar a nadie. Comprueba también el año del edificio con lo que diga el anuncio.
3. Monta la **ficha**: dirección, barrio y distrito, municipio y provincia, CP, precio pedido, m², €/m², habitaciones, baños, planta, ascensor, exterior, año, estado, comunidad, extras, honorarios de agencia a cargo del comprador (si el anuncio los dice), lo del Catastro y enlace.

## 3. Fase 2 · Los 5 agentes, a la vez
Lanza **los 5 en un solo mensaje** con la herramienta de agentes (Agent/Task), en paralelo; no esperes a uno para lanzar el siguiente. A cada uno le das la ficha completa y su encargo, copiado de `referencias/agentes.md`:

| Agente | Qué mira | Peso en la nota |
|---|---|---|
| 1. Precio frente a la zona | Pisos parecidos en venta, €/m² del barrio y precio real escriturado → valor estimado | 30 % |
| 2. Barrio | Colegios, seguridad, transporte, servicios, zonas verdes | 20 % |
| 3. Números | Gastos de compra (ITP de su comunidad), hipoteca, alquiler y rentabilidad | 20 % |
| 4. Mercado | Evolución del €/m², tiempo de venta, Euríbor | 15 % |
| 5. El piso y su anuncio | El piso en sí (año, planta, luz, estado, eficiencia) y el anuncio listo para el portal | 15 % |

Al agente 3 dile también la ruta completa de `scripts/cuota.py` (cuota, ahorro necesario y rentabilidad). Cada agente devuelve su parte en un bloque ```json (formato en `referencias/formato-datos.md`) y sus fuentes con enlace. Si uno falla, sigue con los demás y marca su parte como «sin datos». Mientras trabajan, avisa en una línea cuando termine cada uno.

## 4. Fase 3 · Nota, veredicto e informe
1. **Nota final** = 0,30 × precio + 0,20 × barrio + 0,20 × números + 0,15 × mercado + 0,15 × piso. Redondea.
2. **Veredicto** (una palabra o dos, en mayúsculas):
   - Comprar: ≥70 «BUENA COMPRA» · 40-69 «NEGOCIA» · <40 «CARO».
   - Vender: precio pedido dentro del rango «PRECIO BIEN PUESTO» · por encima «POR ENCIMA DEL MERCADO» · por debajo «POR DEBAJO DEL MERCADO».
   - Y una **frase** que lo explique con una cifra («Pide un 9 % más que lo que valen los pisos parecidos del barrio»).
3. **Valor estimado:** el rango del agente 1, contrastado con el precio escriturado (los anuncios suelen estar por encima de lo que se acaba firmando: dilo). **Oferta** para abrir y tope (si compra) y **precio para anunciarlo** (si vende).
4. **Tres claves** para el resumen, de lo que más pesa a lo que menos, y los **pasos** concretos (qué pedir al vendedor, qué comprobar, qué ofrecer).
5. Escribe `datos.json` en la carpeta de trabajo **con la herramienta de escribir archivos** (no con un script), con el formato de `referencias/formato-datos.md` (no hace falta leer `informe.py`), y crea el informe:
   ```bash
   python3 <carpeta de esta skill>/scripts/informe.py datos.json informe-valoracion-<calle>-<numero>.pdf
   ```
   Hace un PDF A4 de 6 páginas (portada con la nota, resumen y ficha, precio frente a la zona, barrio y mercado, números, qué hacer y el anuncio) con Chrome, Edge, Brave o Chromium. Si no hay ninguno, deja el HTML: dile que lo abra y use Imprimir → Guardar como PDF. No hace falta instalar nada. No hace falta revisarlo página a página: el script ya lo maqueta.
6. **En el chat**, corto: nota y veredicto, valor estimado, las tres claves, la ruta del PDF y el aviso de que no es una tasación oficial.

## Reglas
- **Nada inventado.** Cada cifra sale de una fuente con enlace o de un cálculo que se puede repetir. Si un dato no aparece, se pone «—» y se dice. Un precio de anuncio no es un precio de venta: llámalo «precio pedido».
- **Siempre en euros y m²**, con formato español (239.000 €, 3.064 €/m²). Fechas de los datos al lado de cada cifra («oct. 2026»).
- **Datos personales fuera:** ni el nombre del vendedor ni del dueño, ni puertas concretas si no hacen falta. El Catastro público no da titulares y no se buscan.
- **Prudente con lo que no se sabe:** si un comparable es dudoso o hay pocos, la nota del agente baja y se dice «confianza baja».
- **El informe en español claro**, sin jerga de inversor (nada de «cap rate», «BRRRR» o «cash-on-cash»): rentabilidad bruta y neta, cuota, entrada.
- Tarda unos minutos. Si el usuario solo quiere una idea rápida («¿está caro?»), hazlo tú sin agentes, con 3-4 búsquedas, y ofrece el informe completo.

Basada en `ai-realestate-claude` de Zubair Trabzada (licencia MIT), rehecha para España: fuentes españolas, Catastro, ITP por comunidad, euros y metros, y el informe en español.

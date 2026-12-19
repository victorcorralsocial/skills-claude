# Skills de Claude en español

Skills que hago y pruebo para mis vídeos. Casi todas son un archivo de texto con instrucciones para Claude, sin código. La excepción es `mi-editor`, que trae unos scripts para escuchar y montar el vídeo en tu ordenador (puedes leerlos en su carpeta).



## Revisa un coche de segunda mano antes de comprarlo (España)

Una skill para **Claude Code** (plan de pago de Claude, desde Pro): le pegas el anuncio de un coche y **cinco agentes a la vez** lo revisan: uno compara el precio con coches parecidos, otro mira qué suele fallar en ese motor y lo que toca cambiar, otro los papeles y la garantía, otro lo que pagas de verdad (impuestos, seguro y financiación) y el último la letra pequeña del anuncio. Te da una nota de 0 a 100, cuánto vale, cuánto ofrecer y hasta dónde subir, qué preguntar al vendedor y qué mirar en la prueba, y un **informe PDF de 6 páginas**. **No sustituye a un mecánico.**

Escrita desde cero en español.

Probada en diciembre de 2026 con el anuncio público de un SEAT Ateca de 2020 marcado como «súper oferta»: el precio grande solo valía financiando seis años (al contado eran 3.250 € más) y la garantía no cuadraba. Nota 50, «cuidado», en 3 minutos.

Guía con cómo instalarla, cómo usarla, mi prueba y lo que tienes que saber: https://claude.ai/artifact/Ry6BsK6oponNVGdEG96Gur

| Skill | Descarga |
|---|---|
| **revisar-coche** (hace falta Python 3; el PDF sale con Chrome, Edge o Brave) | [revisar-coche.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v34/revisar-coche.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `revisar-coche` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code en una carpeta, escribe `/revisar-coche Quiero comprar este coche. Te pego el anuncio:` y pega el texto del anuncio debajo.

## Escudo: revisa una skill antes de instalarla

Una skill para **Claude Code** (y para la app de Claude) que lee otra skill o plugin entero **sin ejecutar nada**: el SKILL.md, el README, los scripts, los archivos aparte, lo que va en base64 y los caracteres invisibles. **Cuatro revisores a la vez** miran los comandos, adónde van tus datos, los permisos que pide y si se parece a ataques documentados, y te dice en llano si **instalarla, instalarla con cuidado o no instalarla**, con el archivo y la línea. **No es una garantía al 100 %**: instala solo de fuentes que conozcas y vuelve a revisar si se actualiza.

Escrita desde cero en español. Las ideas de qué buscar vienen de los escáneres de [Sentry](https://github.com/getsentry/skills) y [Cisco](https://github.com/cisco-ai-defense/skill-scanner) (Apache 2.0), sin copiar su código: créditos en `escudo/CREDITOS.md`.

Probada en diciembre de 2026 con ocho skills, cuatro con trampas inertes copiadas de ataques reales: pilló las cuatro y no se inventó problemas en las limpias.

Guía con cómo instalarla, cómo usarla, las 5 señales de alarma, mi prueba y las fuentes: https://claude.ai/artifact/5c19ffktKPRfpJdGLJFpGi

| Skill | Descarga |
|---|---|
| **escudo** (hace falta Python 3; no instala nada ni se conecta a internet) | [escudo.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v33/escudo.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `escudo` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Deja la skill que quieras revisar en una carpeta normal, abre Claude Code al lado y escribe `/escudo Me he bajado esta skill y la tengo en ./descargas. Antes de instalarla, revísamela y dime si puedo instalarla.`

## Tu contable dentro de Claude: los tickets del mes, listos para el gestor (España)

Una skill para **Claude Code** (plan de pago de Claude, desde Pro): le pasas la carpeta con las fotos y los PDF de tus tickets y facturas del mes y **cuatro agentes a la vez** los revisan: uno relee cada documento y dice si vale como factura, otro calcula el IVA que puedes deducir en el 303, otro si desgrava en la renta y en qué categoría, y el último lo que falta, con los mensajes para los proveedores ya escritos. Rehace el IVA de cada línea con un script, quita duplicados, encuentra facturas a nombre de otro y te deja un **Excel de 5 hojas** con el libro registro de facturas recibidas como la plantilla de la Agencia Tributaria. **No sustituye a tu gestor**: es una preparación para autónomos en estimación directa (territorio común).

Parte de la idea de [invoice-organizer](https://github.com/ComposioHQ/awesome-claude-skills/tree/master/invoice-organizer) (ComposioHQ, Apache 2.0), rehecha desde cero para España: no copia su texto ni su código.

Probada el 10-12-2026 con el mes de una diseñadora inventada (14 tickets y facturas con nueve trampas escondidas): las nueve, ninguna inventada, y 53,70 € de IVA deducible, lo mismo que la solución hecha a mano, en 5 min 17 s.

Guía con cómo instalarla, cómo usarla, qué pedir en cada ticket, mi prueba y el prompt para hacerlo sin Claude Code: https://claude.ai/artifact/Soy6LZh2ydUYapd2Ws9Y6M

| Skill | Descarga |
|---|---|
| **contable** (hace falta Python 3; el Excel lo hace sin instalar nada más) | [contable.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v31/contable.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `contable` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code en la carpeta de tus tickets y escribe `/contable Te paso los tickets y facturas de noviembre (están en esta carpeta). Déjamelo listo para la gestoría. Soy [a qué te dedicas] autónomo, mi NIF es [tu NIF]. [El coche y el móvil los uso también para lo personal.]`

## El analista de un banco de inversión dentro de Claude (bolsa de España, Europa y EE. UU.)

Una skill para **Claude Code** (plan de pago de Claude, desde Pro): le dices una empresa que cotiza (Inditex, Iberdrola, Nvidia, Apple…) y Claude baja su cotización y sus cuentas de fuentes públicas (sin claves), busca sus últimos resultados oficiales y **cuatro analistas a la vez** hacen el trabajo de un banco: los resultados, la comparación con la competencia, la valoración con un modelo DCF en tres escenarios y los riesgos y las fechas que vienen. Un jefe de análisis revisa que todo cuadre y escribe una **nota en PDF de 6 páginas** en español, con el modelo DCF en Excel. **Sin recomendación de compra ni precio objetivo. No es asesoramiento financiero.**

Parte de las skills oficiales de Anthropic para la banca ([anthropics/financial-services](https://github.com/anthropics/financial-services), Apache 2.0): sus métodos (`earnings-analysis`, `comps-analysis`, `dcf-model`, `thesis-tracker` y `catalyst-calendar`) van sin cambios en `referencias/metodos-anthropic/`, con su licencia y su procedencia (`NOTICE.md`). La skill, los scripts y la nota en español son míos (MIT).

Probada el 10-12-2026 con Nvidia (6 min 41 s: el jefe de análisis corrigió a un analista que tenía una noticia vieja) y con Inditex (cifras iguales a las oficiales del 02-12-2026).

Guía con cómo instalarla, cómo usarla, cómo leer la nota, las skills oficiales de Anthropic, el prompt para hacerlo sin Claude Code y mis pruebas: https://claude.ai/artifact/5F1DGeeqwwyEpf42HSdQsM

| Skill | Descarga |
|---|---|
| **analista-de-banco** (hace falta Python 3; el PDF sale con Chrome, Edge o Brave) | [analista-de-banco.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v30/analista-de-banco.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `analista-de-banco` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code en una carpeta para tus análisis y escribe `/analista-de-banco Nvidia. Hazme la nota de sus últimos resultados como un analista de un banco de inversión.`

## 13 inversores legendarios dentro de Claude (bolsa de España, Europa y EE. UU.)

Una skill para **Claude Code** (plan de pago de Claude, desde Pro): le dices una empresa (Inditex, Santander, Nvidia, ASML…) y Claude baja sus cuentas y su cotización de esta semana de fuentes públicas (sin claves), las contrasta con otra fuente, calcula unas 25 métricas con un script y **cinco agentes a la vez** la miran con los métodos publicados de **13 inversores**: Graham, Buffett, Munger, Burry, Pabrai, García Paramés, Lynch, Fisher, Cathie Wood, Druckenmiller, Ackman, Taleb y Damodaran. Cada uno vota por separado (a favor, a la espera o en contra), pueden discrepar, y un gestor da el veredicto del consejo, lo que lo cambiaría y un **informe PDF de 7 páginas**. **No es asesoramiento financiero**: es un análisis educativo, y los trece no son ellos, sino sus métodos publicados.

Probada el 06-12-2026 con seis acciones de verdad (Inditex, Santander contra BBVA, Iberdrola, ASML y Nvidia). Con Nvidia, que había caído un 43 % desde máximos: 2 a favor, 8 a la espera y 3 en contra, «buena empresa, precio exigente», en 6 min 43 s.

Guía con cómo instalarla, qué mira cada uno de los 13, cómo leer el veredicto, el prompt para hacerlo sin Claude Code y mis pruebas: https://claude.ai/artifact/8xswaiMC1PcaVneC6iWY1P

| Skill | Descarga |
|---|---|
| **inversores-legendarios** (hace falta Python 3; el PDF sale con Chrome, Edge o Brave) | [inversores-legendarios.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v29/inversores-legendarios.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `inversores-legendarios` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code en una carpeta para tus análisis y escribe `/inversores-legendarios Analiza Inditex. ¿Qué dirían de ella los 13 inversores?`

## Pagar menos en la renta: lo que se hace antes del 31 de diciembre (España)

Una skill para **Claude Code** (plan de pago de Claude, desde Pro): le pasas tus papeles (nóminas, fondos, facturas, la renta del año pasado) y **cinco agentes a la vez** miran qué puedes hacer **antes del 31 de diciembre** para pagar menos en la renta de 2026: planes de pensiones (también el de tu empresa), inversiones en pérdidas, obras de eficiencia energética, familia y donativos, y las deducciones de tu comunidad. Calcula el impuesto con un script (escala estatal y autonómica) con y sin cada medida, te dice cuánto baja cada cosa y antes de qué fecha, lo que no te toca y por qué, te deja escritos los mensajes para la gestora, el banco o el técnico y un **informe PDF de 6 páginas**. **No sustituye a un asesor fiscal**: es una revisión orientativa, solo para el régimen común (no Navarra ni el País Vasco).

Probada el 06-12-2026 con los papeles de una familia inventada de Valencia (8 cosas que hacer y 7 trampas escondidas): las 8 y ninguna trampa, 3.401 € menos en la renta si lo hacen antes del 31, en 6 min 39 s.

Guía con cómo instalarla, qué papeles pasarle, la chuleta de lo que se puede hacer antes del 31 y mi prueba: https://claude.ai/artifact/Q4tRpmRZ3G63JmxCx2ZddX

| Skill | Descarga |
|---|---|
| **pagar-menos-renta** (hace falta Python 3; el PDF sale con Chrome, Edge o Brave) | [pagar-menos-renta.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v28/pagar-menos-renta.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `pagar-menos-renta` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code en la carpeta donde tengas tus papeles y escribe `/pagar-menos-renta Somos una pareja de [tu comunidad] con dos hijos de [edades]. Mira qué podemos hacer antes del 31 de diciembre para pagar menos en la renta. Los papeles están todos en esta carpeta.`

## Revisar un presupuesto de reforma con Claude (España)

Una skill para **Claude Code** (plan de pago de Claude, desde Pro): le pasas el PDF o la foto del presupuesto de tu reforma y **cinco agentes a la vez** lo revisan: uno mira los precios partida a partida frente a precios de referencia públicos, otro lo que falta (escombros, licencia, boletín…), otro el IVA y los papeles, otro las condiciones (adelanto, plazos, garantía) y el último qué comprobar de la empresa. Comprueba las cuentas con un script, le pone una nota de 0 a 100 con su veredicto (**firma**, **negocia** o **pide otro presupuesto**), te dice qué sobra con su cifra, qué negociar y qué preguntarle al albañil, y te deja un **informe PDF de 6 páginas**. **No sustituye a un aparejador ni a un abogado**: es una revisión orientativa.

Probada el 02-12-2026 con un presupuesto de ejemplo de baño y cocina (empresa inventada, 18.803,86 €): 5 min 1 s; nota 46/100, «pide otro presupuesto», con una partida cobrada dos veces, la mitad por adelantado sin fecha y un descuento por pagar en efectivo que, desde el 1 de diciembre de 2026, te quita el IVA reducido.

Guía con cómo instalarla, cómo pasarle tu presupuesto y mi prueba: https://claude.ai/artifact/EztUTMVFGgCxNUJgk31bSq

| Skill | Descarga |
|---|---|
| **revisar-presupuesto** (hace falta Python 3; el PDF sale con Chrome, Edge o Brave) | [revisar-presupuesto.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v27/revisar-presupuesto.zip) |

### Cómo se instala
Descomprime el zip y copia la carpeta `revisar-presupuesto` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code en la carpeta donde tengas el presupuesto y escribe `/revisar-presupuesto Me han pasado este presupuesto para reformar el baño y la cocina: presupuesto.pdf` (con tu obra y el nombre de tu archivo).

## MiroFish en tu ordenador: gente que no existe opina de tu negocio

No es una skill: es lo que hace falta para usar **MiroFish** gratis en tu Mac, con su versión local [MiroFish-Offline](https://github.com/nikmcfly/MiroFish-Offline) (sin claves ni cuentas). Le das un documento con tu idea de negocio, se inventa a la gente que la rodea (clientes, la competencia, una asociación, Hacienda…), la suelta en un Twitter y un foro de mentira a discutir y al final te deja un informe y te deja hablar con cualquiera de ellos. **No son clientes de verdad**: sirve para ver por dónde te pueden atacar, no para fiarte de lo que dicen.

Probado del 25-11 al 02-12-2026 en un Mac M4 con 24 GB: una gestoría por WhatsApp inventada, 27 personas, 25 rondas, 218 mensajes en español y unas 2 h de punta a punta. Con el modelo gratis acaban casi todos de acuerdo y alguno se lía de personaje.

Guía con cómo instalarlo (a mano o con un mensaje para Claude Code), cómo usarlo y lo que sale mal: https://claude.ai/artifact/VFn1Mtu9KE3hP77ufZE8P1

| Archivo | Descarga |
|---|---|
| **Plantilla del documento de tu idea** (con la pregunta para pegar en MiroFish) | [plantilla-tu-idea.md](https://github.com/victorcorralsocial/skills-claude/releases/download/v26/plantilla-tu-idea.md) |
| **Ejemplo:** la gestoría por WhatsApp de mi prueba | [ejemplo-gestoria-whatsapp.md](https://github.com/victorcorralsocial/skills-claude/releases/download/v26/ejemplo-gestoria-whatsapp.md) |
| **Arrancar y parar** (Mac; van dentro de la carpeta `MiroFish-Offline`) | [arrancar.sh](https://github.com/victorcorralsocial/skills-claude/releases/download/v26/arrancar.sh) · [parar.sh](https://github.com/victorcorralsocial/skills-claude/releases/download/v26/parar.sh) |

MiroFish es de [666ghj](https://github.com/666ghj/MiroFish) y la versión local, de [nikmcfly](https://github.com/nikmcfly/MiroFish-Offline), las dos con licencia AGPL-3.0. Aquí no va su código: solo la plantilla, el ejemplo y dos scripts míos para encenderlo y apagarlo.

### Cómo se instala
Hace falta Homebrew y Docker Desktop. Los pasos, en la carpeta [`mirofish`](mirofish/README.md). Tarda unos 30 min, casi todo en bajar el modelo de IA (4,7 GB). Después: `./arrancar.sh`, abre la web y sube tu documento.

## Valorar un piso con Claude (España)

Una skill para **Claude Code** (plan de pago de Claude): le pegas el anuncio de un piso y **cinco agentes a la vez** lo estudian: uno lo compara con pisos parecidos de la zona, otro mira el barrio, otro hace las cuentas (gastos de compra, hipoteca y alquiler), otro lee el mercado y el último revisa el piso y su anuncio. Consulta el **Catastro** (público, sin datos del dueño), le pone una nota de 0 a 100, te dice cuánto vale, cuánto ofrecer y hasta dónde subir, y te deja un **informe PDF de 6 páginas**. Sirve para comprar y para vender. **No es una tasación oficial**: es una valoración orientativa con datos públicos.

Probada el 25 y el 30-11-2026 con dos anuncios reales de València: 3 min 44 s de principio a fin; nota 67/100, «negocia», con la comisión de la agencia que pagaba el comprador encontrada en la letra pequeña.

Guía con cómo instalarla, cómo pedírsela (comprar o vender) y mi prueba: https://claude.ai/artifact/PGbCx3uomUW8xDAH5Jam19

| Skill | Descarga |
|---|---|
| **valorar-piso** (hace falta Python 3; el PDF sale con Chrome, Edge o Brave) | [valorar-piso.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v25/valorar-piso.zip) |

Basada en [ai-realestate-claude](https://github.com/zubair-trabzada/ai-realestate-claude) de Zubair Trabzada (MIT), que está hecha para EE. UU. y aquí no arrancaba: rehecha para España (Catastro, ITP por comunidad, euros, metros y el informe en español). Su `LICENSE` va dentro.

### Cómo se instala
Descomprime el zip y copia la carpeta `valorar-piso` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). Abre Claude Code y escribe `/valorar-piso Quiero comprar este piso. Te pego el anuncio:` y pega el texto del anuncio (en la página del anuncio: seleccionar todo, copiar y pegar).

## Day Trader: tu mesa de trading dentro de Claude (11 skills para Claude Code)

Once skills de Jake Schincariol para **Claude Code** (plan de pago de Claude), cada una con el trabajo de un trader: una mira casi 6.000 gráficas de la bolsa de EE. UU. en cinco minutos, otra lee las noticias, otras te dicen cuándo entrar y cuándo salir, otra vigila lo que compran los políticos de EE. UU. y la más loca, antes de que compres, se imagina 10.000 futuros para esa acción y te dice si tienes ventaja o estás apostando. No compran nada sin tu sí y vienen en modo prueba.

Probadas con un viernes de bolsa de verdad (20-11-2026): de 119 acciones que se disparaban, solo vio ventaja en 3. No es un consejo de inversión.

Guía con cómo montarlo, qué pedirle a cada una y lo honesto: https://claude.ai/artifact/FTMg7ddCCss7P8nWLBgthP

| Proyecto | Descarga |
|---|---|
| **day-trader** (la carpeta `mesa-de-trading`, lista para abrir en Claude Code; hace falta Python 3) | [mesa-de-trading.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v24/mesa-de-trading.zip) |

Son las [11 skills de Day Trader](https://github.com/Jakeschincariol/day-trader-skill) (MIT, commit 3d0f4ef), sin cambios y con su `LICENSE`, ya colocadas en `.claude/skills/`. Solo lleva un `LEEME.md` en español.

## Enrutador para Codex: el mismo trabajo gastando la mitad de límite

Una skill mía, en español, para **Codex de OpenAI** (la app de Codex o la terminal). Escribes `$enrutador` y la tarea, y el modelo que tienes elegido (lo normal, GPT-6.2 Sol) hace de jefe: decide, encarga, comprueba y contesta. El trabajo pesado (leer o resumir documentos largos, programar, arreglar fallos) se lo encarga a **GPT-6 Luna**, unas 20 veces más barata. Si Luna falla la comprobación dos veces, sube a **GPT-6.1 Terra** y, si tampoco, lo termina el jefe. Lo corto lo hace el jefe solo. En la primera línea de la respuesta te dice quién ha hecho qué.

Probada del 25 al 26-11-2026 con mi cuenta de ChatGPT Plus: programar una app de gastos, de 3,95 a 1,97 créditos con GPT-6.2 Sol (con GPT-6 Sol, −53 % de media en 4 pruebas); resumir una ley de 29.518 palabras, −53 %; analizarla, −58 %; una tarea mediana, −27 %; algo corto, lo mismo.

Guía con cómo instalarla, cómo usarla y dos ajustes que suman: https://claude.ai/artifact/NueaBtX4e8aTtXDqaxogmp

| Skill | Descarga |
|---|---|
| **enrutador (Codex)** | [enrutador-codex.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v23/enrutador-codex.zip) |

No es la misma que la carpeta `enrutador` de este repositorio, que es para Claude Code.

### Cómo se instala
Descomprime el zip y copia la carpeta `enrutador` en `~/.agents/skills/` (en Windows, `C:\Users\TU_USUARIO\.agents\skills\`). Si la quieres solo para un proyecto, cópiala en `.agents/skills/` dentro de la carpeta del proyecto. Si no aparece, cierra y vuelve a abrir Codex. Se usa con GPT-6.2 Sol (o Astra) en el selector, escribiendo `$enrutador` y la tarea. Si usas Codex en la terminal, actualízalo para ver GPT-6.2 Sol.

## Decisiones: 3 skills para decidir mejor con Claude

Tres skills para antes de una decisión importante (una hipoteca, cambiar de trabajo, montar un negocio): **grill-me** te interroga por rondas, con su respuesta recomendada en cada pregunta; **wait-what** te vuelve a explicar lo último en lenguaje sencillo; y **to-questionnaire** te prepara un cuestionario para la persona que sabe lo que tú no (el banco, el gestor, recursos humanos). Funcionan en la app de Claude y en Claude Code.

Probadas el 22 y el 24-11-2026: con una hipoteca inventada, 22 preguntas en dos rondas, el problema que no se veía («la cuota no es el problema, el problema es la entrada») y un cuestionario de 29 preguntas para el banco.

Guía con cómo instalarlas, cómo se usan, cinco decisiones para probarlas y mi prueba: https://claude.ai/artifact/GbNfwTCQqDcJF7CcC1YSRq

| Skills | Descarga |
|---|---|
| **Las 3 juntas** (grill-me, wait-what y to-questionnaire) | [las-3-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v22/las-3-skills.zip) |

Cada una suelta, en la [release v22](https://github.com/victorcorralsocial/skills-claude/releases/tag/v22).

Son una adaptación al español de las skills de [Matt Pocock](https://github.com/mattpocock/skills) (MIT): traducidas, `grill-me` y `grilling` en una sola y sin `disable-model-invocation`, para que también funcionen en la app de Claude. Su `LICENSE` va dentro de cada carpeta.

### Cómo se instalan
En **Claude** (web o app del ordenador): **Personalizar → Skills → + → Crear skill → Subir una skill** y elige el `.zip` de cada una, sin descomprimirlo. `las-3-skills.zip` hay que descomprimirlo primero: dentro van los 3 zips. Hace falta tener activada la ejecución de código (Ajustes → Capacidades). En **Claude Code**, descomprime cada zip en `~/.claude/skills/`.

## Clona cualquier web con Claude (plantilla)

No es una skill: es una carpeta para abrir en **Claude Code** (plan de pago de Claude) con el comando `/clone-website`. Le das la dirección de una web y Claude la mira en ordenador y en móvil, se baja sus fotos, la construye y se compara con la original hasta que cuadran. La copia se queda en tu ordenador: no se publica nada. Después le pides que la mejore o que use ese diseño para tu negocio, sin nada de la web original.

Probada: la portada de apple.com en 34 minutos, sin tocar nada a mano; mejorada después hasta sacar 100 en accesibilidad y SEO en Lighthouse (la de Apple saca 92); y convertida en la web de una panadería inventada.

Guía con los pasos, los mensajes para copiar (clonar, mejorarla y hacerla tuya) y mi prueba: https://claude.ai/artifact/Nj7sxT2bmNsXZ7hT8dMQsR

| Proyecto | Descarga |
|---|---|
| **clonar-webs** (la carpeta `clonador-webs`, lista para abrir en Claude Code; hace falta Node.js 24 o más nuevo) | [clonador-webs.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v21/clonador-webs.zip) |

Es la plantilla [AI Website Cloner Template](https://github.com/JCodesMore/ai-website-cloner-template) de JCodesMore (MIT), sin cambios y con su `LICENSE`. Solo lleva un `LEEME.md` en español. Lo de la web que copies (logo, textos, fotos) es de su dueño: úsala para aprender, para rehacer tu propia web o como base que cambias entera por lo tuyo.

## Segundo cerebro: Claude + Obsidian (plantilla)

No es una skill: es una carpeta lista para abrir en **Obsidian** (gratis) y en la **app de Claude para ordenador** (pestaña Cowork o Code, plan Pro o superior). Tú metes tus cosas en `fuentes/` (notas del móvil, PDF, apuntes, transcripciones) y Claude las convierte en notas enlazadas: una por persona, proyecto, cliente, idea o tema, con su grafo de relaciones. Después le preguntas lo que quieras y contesta citando tus notas. Sin código: el `CLAUDE.md` de la carpeta son las instrucciones que sigue Claude (tres órdenes: «mete esto», preguntar y «revísalo»).

Probada: con tres fuentes de prueba, Claude creó 22 notas enlazadas sin un solo enlace roto.

Guía con los pasos para Mac y Windows, las órdenes para copiar y el cerebro de ejemplo: https://claude.ai/artifact/2puB8jtrc5iab3oimKuqGA

| Proyecto | Descarga |
|---|---|
| **segundo-cerebro** (la carpeta `Mi cerebro` + `GUIA-PASO-A-PASO.md`, para Mac y Windows) | [segundo-cerebro.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v20/segundo-cerebro.zip) |
| **Cerebro de ejemplo** (el del vídeo: una interiorista inventada, 673 notas, para ver el grafo sin meter nada tuyo) | [cerebro-de-ejemplo.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v20/cerebro-de-ejemplo.zip) |

### Cómo se usa
Descomprime el zip, mueve `Mi cerebro` a Documentos (mejor fuera de iCloud, OneDrive o Google Drive), ábrela en Obsidian con «Abrir carpeta como bóveda» y, en la app de Claude, elige esa carpeta. La primera orden y el resto están en `GUIA-PASO-A-PASO.md` y en la nota «Cómo usar tu cerebro». No metas contraseñas, DNI, datos bancarios ni datos de salud de otras personas.

La skill `obsidian-markdown` que va dentro (`.claude/skills/`) es la oficial de [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (MIT), sin cambios y con su `LICENSE`.

## Mi Claude ya tiene comercial (9 skills de ventas, ley española)

Nueve skills para vender en España siendo autónomo o pyme: una te busca clientes con el motivo para llamarles, otra investiga la empresa, otra te prepara la visita, otra te dice qué contestar al «es caro», otra a quién llamar esta semana, otra te escribe el primer contacto, otra resume tus visitas con el correo de seguimiento, otra te ordena la hoja de ventas y otra te dice qué clientes se te han ido y cómo recuperarlos. Antes de preparar cualquier contacto miran si la ley española deja usar ese canal con esa persona (LSSI, Circular 1/2023 de la AEPD, RGPD): por ejemplo, no te escriben un correo en frío a una empresa, porque en España tampoco se puede. Fuentes comprobadas a 14-11-2026. No es asesoramiento jurídico.

Obra derivada de los plugins «Sales» y «Small Business» de Anthropic ([anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), Apache 2.0), traducida y modificada. No es un producto de Anthropic ni está respaldada por Anthropic. Su `LICENSE` y su `NOTICE.txt` van dentro de cada carpeta.

| Skills | Descarga |
|---|---|
| **Las 9 juntas** (buscar-clientes, investigar-empresa, preparar-visita, primer-contacto, resumen-llamada, objeciones, a-quien-llamo, hoja-de-ventas y recuperar-clientes) | [las-9-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v19/las-9-skills.zip) |
| **Material inventado del vídeo** (Reformas Albar, para probarlas) | [prueba-comercial.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v19/prueba-comercial.zip) |

Cada una suelta, en la [release v19](https://github.com/victorcorralsocial/skills-claude/releases/tag/v19).

### Cómo se instalan
En **Claude** (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill** y elige los `.zip` de cada skill, sin descomprimirlos (puedes subir los 9 a la vez). `las-9-skills.zip` hay que descomprimirlo primero: dentro van los 9 zips. Hace falta tener activada la ejecución de código (Ajustes → Capacidades).

## Founder: prueba tu negocio antes de montarlo (11 skills para Claude Code)

Once skills que trabajan como una empresa: un consejo que vota tu idea, una que mira la competencia, un panel de 100 clientes simulados, una de precios, una de oferta, un director financiero, marketing, marca, operaciones, lanzamiento y un plan de negocio con veredicto calculado («Rentable», «Todavía no» o «Incompleto»). Las probé el 14-11-2026 con una caja mensual de productos de pueblo: 3,7 sobre 10 del consejo, 7 de 100 clientes la compraban y el primer año perdía 6.713 €.

No son mías: son de [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) (MIT), sin cambios y con su `LICENSE` dentro de cada carpeta.

Guía con cómo instalarlas, qué pedirle a cada una y la prueba entera: https://claude.ai/artifact/WttXqGNVmbTevgN9XqtZVQ

| Skills | Descarga |
|---|---|
| **Las 11 juntas** (founder-board, competitors, consumer, pricing, offer, cfo, marketing, brand, ops, launch y plan) | [founder-11-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v16/founder-11-skills.zip) |

### Cómo se instalan
Van en **Claude Code** (pestaña Code de la app de Claude para ordenador, o la terminal), con un plan de pago. Descomprime el zip y copia las 11 carpetas en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). En una conversación nueva, escribe `/founder` y te salen las 11.

## Panel de vida: tu día en una página, hecho con Claude Code

No es una skill: es una página que hice con Claude Code para abrirla cada mañana. Agenda del día con los huecos libres y el tiempo, calendario (Google, Outlook o cualquiera con enlace iCal), lo que vence (seguro, ITV, IBI, DNI, garantías), dinero del mes con previsión, suscripciones, hábitos con rachas, salud, objetivos del año, la gente con la que quieres hablar y tus huchas. HTML, CSS y JavaScript normales: se abre con doble clic, sin instalar nada. Trae **datos de ejemplo**; los tuyos se los das a Claude Code.

Guía con los 5 pasos, los prompts exactos, tu calendario (Google, Outlook/Teams o cualquiera con enlace iCal) y de dónde sacar cada dato: https://claude.ai/artifact/EdBWRwKHQNPkVGhvhrhuB2

| Proyecto | Descarga |
|---|---|
| **panel-de-vida** | [panel-de-vida.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v15/panel-de-vida.zip) |

### Cómo se usa
Descomprime el zip, abre la carpeta `panel-de-vida` en **Claude Code** (pestaña Code de la app de Claude para ordenador, plan Pro o superior) y dile: «Vamos a cambiar los datos de ejemplo por los míos. Pregúntame uno a uno». Para tu agenda: «actualiza el panel» (lee el `CLAUDE.md` de la carpeta).

## Detective: ¿esta tienda online es una estafa? (Claude y ChatGPT)

Una skill mía, en español, para quien compra en España. Le pasas el enlace de una tienda que no conoces y busca pruebas antes de que pagues: avisos de la OCU, INCIBE, la Guardia Civil y la prensa; edad del dominio (y si es de segunda mano); de quién es de verdad el CIF que enseña; precios frente a la web oficial; formas de pago; textos copiados de otras tiendas; sellos falsos y reseñas de fuera. **Nunca dice que una tienda es segura**: lo más alto es «No he encontrado señales de alarma», siempre con cómo pagar para no perder el dinero. Si ya has pagado, te dice qué hacer con tu banco.

Probada el 12-11-2026 en Claude y en ChatGPT con tiendas falsas denunciadas por la OCU, la Guardia Civil y Maldita (todas en rojo) y con tiendas legales (ninguna acusada).

Guía: https://claude.ai/artifact/EQPaon8rPujn5qeJaNVoZ6

| Skill | Descarga |
|---|---|
| **detective** | [detective.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v14/detective.zip) |

Toma ideas de método de is-website-safe (ClaudSkills) y de [scam-site-investigation](https://github.com/rickyananda/hermes-skills) (MIT), sin copiar su texto. Lleva un script de Python (`scripts/comprobar.py`, sin librerías de fuera) que comprueba el CIF y la edad del dominio con fuentes públicas.

### Cómo se instala
- **Claude** (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill** y elige el zip. Se usa con `/detective` y el enlace.
- **ChatGPT** (app del ordenador, modo Work): adjunta el zip y escribe `Mete esta skill en ~/.codex/skills/`. Se usa con `/detective` y el enlace.

## Enrutador: tres cerebros para que no se te funda el límite de Claude

Una skill mía, en español, para **Claude Code**. Escribes `/enrutador` y lo que necesitas, y Claude reparte el trabajo: lo mecánico y largo (resumir un PDF, traducir un documento) se lo pasa a ayudantes con **Haiku**, que cuesta unas 40 veces menos que Opus; los análisis extensos, a **Sonnet**; y las decisiones se las queda **Opus**, que además revisa lo que le traen. En la primera línea de la respuesta te dice qué modelo ha hecho cada cosa.

Probada el 9 y el 10-11-2026 con leyes del BOE (26 ejecuciones con y sin la skill, a precio de API): resumir, ~20 % menos; traducir, ~40 % menos; analizar, ~10 % menos. En preguntas cortas no ahorra nada: ahí contesta Opus directamente.

Guía con cómo instalarla, cuándo usarla y mis pruebas: https://claude.ai/artifact/RPkQZh1cmS2PuPTXDXxtWA

| Skill | Descarga |
|---|---|
| **enrutador** | [enrutador.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v13/enrutador.zip) |

La idea de delegar en ayudantes con otro modelo viene de [model-router](https://github.com/imskyleen/model-router) (MIT); el texto y las reglas son propios.

### Cómo se instala
Va en **Claude Code** (pestaña Code de la app de Claude para ordenador, o la terminal), con un plan de pago. Descomprime el zip y copia la carpeta `enrutador` en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). En una conversación nueva, escribe `/enrutador` y la tarea.

## Replica: clona la app que pagas cada mes (11 skills para Claude Code)

Once skills que trabajan como un equipo: una estudia la app, otra la planea, otra la diseña, otra la programa, otra la prueba, otra la compara con la original, otra lee lo que odian sus usuarios en reseñas reales, otra le pone nombre, otra le hace la web y la última te dice qué hace falta para publicarla. Las probé el 9-11-2026 rehaciendo lo principal de una app de dividir gastos: 34 minutos, 23 de 23 pruebas en verde y 105 reseñas leídas.

No son mías: son de [Jakeschincariol/replica-skill](https://github.com/Jakeschincariol/replica-skill) (MIT), sin cambios y con su `LICENSE` dentro de cada carpeta.

Guía con cómo instalarlas, qué pedirle a cada una y la prueba entera: https://claude.ai/artifact/Mx57pY1kBm9w1Rc6fm8uf9

| Skills | Descarga |
|---|---|
| **Las 11 juntas** (replica-recon, architect, design, build, backend, test, diff, entrepreneur, brand, launch y deploy) | [replica-11-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v12/replica-11-skills.zip) |

### Cómo se instalan
Van en **Claude Code** (pestaña Code de la app de Claude para ordenador, o la terminal), con un plan de pago. Descomprime el zip y copia las 11 carpetas en `~/.claude/skills/` (en Windows, `C:\Users\TU_USUARIO\.claude\skills\`). En una conversación nueva, escribe `/replica` y te salen las 11.

## Buscar trabajo: tu IA te busca un trabajo mejor (Claude y ChatGPT)

Una skill mía, en español, que funciona en Claude y en ChatGPT. Le das tu CV, cuánto quieres cobrar y qué jornada, y busca ofertas reales (con el conector de Indeed, por internet o las que le pegues), les pone nota de 1 a 5 frente a tu CV, te dice a cuáles no apuntarte y por qué, te enseña el CV ideal de ese puesto y adapta el tuyo a la mejor oferta, sin inventarse nada, en un Word listo para enviar. Probada el 6-11-2026 en la app de Claude (Pro) y en la de ChatGPT (Plus, modo Work) con un CV inventado.

No se apunta a nada ni envía nada: decides tú. Lleva dos scripts de Python (sin librerías de fuera) para calcular la nota, hacer el panel y crear el Word; puedes leerlos en su carpeta.

| Skill | Descarga |
|---|---|
| **buscar-trabajo** | [buscar-trabajo.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v10/buscar-trabajo.zip) |
| CV inventado para probarla (Javi) | [cv-javi-inventado.pdf](https://github.com/victorcorralsocial/skills-claude/releases/download/v10/cv-javi-inventado.pdf) |

Toma ideas de método de [career-ops](https://github.com/career-ops-hq/career-ops) y [ResumeSkills](https://github.com/Paramchoudhary/ResumeSkills) (MIT), sin código ni texto copiados: ver `buscar-trabajo/CREDITOS.md`.

### Cómo se instala
- **Claude** (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill** y elige el zip. Se usa con `/buscar-trabajo`.
- **ChatGPT** (app del ordenador, modo Work): adjunta el zip y escribe `Mete esta skill en ~/.codex/skills/`. Se usa con `@Buscar Trabajo`.

## Mi Claude tiene diseñadores: logo, web y presentación

Tres skills de diseño que, en el mismo chat, hacen el logo de un negocio (con todos sus archivos), la web con ese logo y la presentación para el banco o un cliente, con los mismos colores. Probadas en la app de Claude (plan Pro) el 2-11-2026 con un negocio inventado: Doce Horas, la panadería de Marta.

No son mías: son de sus autores en GitHub, con licencia MIT. Los zip son los originales, sin cambios, con su `LICENSE` dentro (a `frontend-slides` le he añadido la de su repositorio, que no venía en el zip).

| Skill | Para qué | Autor | Descarga |
|---|---|---|---|
| **logo-design** | Tres propuestas con su idea, y el logo final con sus versiones, maquetas y guía de uso. | [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) | [logo-design.zip](https://github.com/kaankiziltug/logo-design-skill/releases/latest/download/logo-design.zip) (de su autor) |
| **design-taste-frontend** | Una web de una página con dirección de arte propia, sin plantilla. | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | [design-taste-frontend.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v7/design-taste-frontend.zip) |
| **frontend-slides** | Presentaciones en HTML con animaciones, con tu logo y tus colores. | [zarazhangrui/frontend-slides](https://github.com/zarazhangrui/frontend-slides) | [frontend-slides.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v7/frontend-slides.zip) |

Guía con los tres mensajes de la prueba y buenas prácticas: https://claude.ai/artifact/QRv96nKpYCPEedD26tLxKv

### Cómo se instalan
1. Descarga los tres `.zip` (no los descomprimas).
2. En Claude (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill**.
3. Elige los tres a la vez y súbelos.
4. Empieza el mensaje con `/logo-design`, `/design-taste-frontend` o `/frontend-slides`. En el mismo chat y en ese orden, cada una usa lo que hizo la anterior.

## Mi Claude tiene gestoría propia: 9 skills para autónomos en España

El paquete «Small Business» de Anthropic (44 skills para pequeños negocios de EE. UU.) reducido a las 9 que le sirven a un autónomo o una pyme en España y adaptado a sus impuestos: IVA, IRPF, cuota de autónomos y modelos 303 y 130. Cada skill lleva 3 fichas con 101 reglas en total, cada una con su cita literal y su enlace oficial (BOE, Agencia Tributaria y Seguridad Social), comprobadas el 27-10-2026. Funcionan con PDF, Excel o fotos, sin conectar nada.

**No es asesoramiento fiscal ni sustituye a tu gestor.** Sirve para llegar a él con todo ordenado y revisado. No presentan, no pagan ni envían nada: preparan borradores.

| Skill | Para qué | Descarga |
|---|---|---|
| **trimestre** | Con tus facturas, tickets y cuentas calcula el 303 (IVA) y el 130 (IRPF), señala cada error con su norma y deja el borrador con las casillas. | [trimestre.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/trimestre.zip) |
| **cobrar-facturas** | «¿Quién me debe dinero?»: un mensaje para cada cliente con su tono, el interés de demora y los 40 € por costes de cobro. | [cobrar-facturas.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/cobrar-facturas.zip) |
| **caja** | «¿Llego a fin de mes?»: previsión a 30, 60 y 90 días, separando lo que es de Hacienda. | [caja.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/caja.zip) |
| **revisar-facturas** | Revisa cada factura o ticket: datos obligatorios, IVA y retención, y si desgrava en el IRPF y en el IVA. | [revisar-facturas.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/revisar-facturas.zip) |
| **calendario-fiscal** | Qué presentar y pagar, y cuándo (303, 130, 111, 115, 349, 390, 347, renta, cuota), por urgencia. | [calendario-fiscal.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/calendario-fiscal.zip) |
| **presupuesto** | Presupuestos con el IVA y la retención bien puestos y condiciones claras para cobrar. | [presupuesto.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/presupuesto.zip) |
| **resenas** | Responde reseñas, también las malas, sin revelar datos del cliente y sin saltarte la ley. | [resenas.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/resenas.zip) |
| **redes-negocio** | Las 3-5 publicaciones de la semana para las redes del negocio. | [redes-negocio.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/redes-negocio.zip) |
| **resumen-lunes** | Una página para empezar la semana: dinero, cobros, pagos, plazos y lo primero que haría. | [resumen-lunes.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/resumen-lunes.zip) |

Las 9 de una vez: [las-9-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/las-9-skills.zip) (este sí hay que descomprimirlo: dentro están los 9 `.zip`). Para probarlas, las cuentas inventadas del vídeo: [prueba-trimestre.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/prueba-trimestre.zip) (16 archivos con errores metidos a propósito) y [facturas-y-cobros-2026.xlsx](https://github.com/victorcorralsocial/skills-claude/releases/download/v6/facturas-y-cobros-2026.xlsx).

Guía con todo el paso a paso: https://claude.ai/artifact/VH8KJ4F97bGxgfUBsEmUEm

### Cómo se instalan
1. Descarga los `.zip` de la tabla (no los descomprimas).
2. En Claude (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill**.
3. Elige los que quieras a la vez y súbelos.
4. Pásale a Claude tus facturas o tu duda («¿cuánto me sale el trimestre?», «¿quién me debe dinero?»): elige solo la skill que toca. También puedes llamarla con `/trimestre`, `/cobrar-facturas`…

### Ojo
- Las normas cambian cada año (cuota de autónomos, interés de demora, plazos): las fichas están comprobadas a 27-10-2026. Lo que estaba pendiente ese día (IVA del alquiler turístico corto y regularización de la cuota, por reales decretos-ley sin convalidar, y la tarifa plana de 2026) va como duda.
- No cubren módulos ni recargo de equivalencia (solo lo básico), Canarias, Ceuta, Melilla, País Vasco ni Navarra, sociedades ni nóminas.
- Créditos: obra derivada del plugin [Small Business de Anthropic](https://github.com/anthropics/knowledge-work-plugins/tree/main/small-business) (Apache 2.0), traducida y modificada. No es un producto de Anthropic ni está respaldada por Anthropic. Su licencia y su aviso van dentro de cada carpeta.

## Find Skills: la skill que te busca skills (Claude y ChatGPT)

La skill más instalada de [skills.sh](https://skills.sh/), con 4 millones de instalaciones. Le dices qué quieres hacer y te busca la mejor skill para eso: qué hace, quién la ha hecho, cuántas instalaciones tiene y cómo se instala. Si no hay ninguna de fiar, te lo dice.

No es mía: es de Vercel ([vercel-labs/skills](https://github.com/vercel-labs/skills/tree/main/skills/find-skills), licencia MIT). El zip es el original, sin cambios, con su `LICENSE` dentro.

| Skill | Para qué | Descarga |
|---|---|---|
| **find-skills** | Busca en skills.sh la mejor skill para lo que quieres hacer y mira si es de fiar (instalaciones, autor y estrellas en GitHub). Va en Claude y en ChatGPT. | [find-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v5/find-skills.zip) |

Guía con todo el paso a paso: https://claude.ai/artifact/CfusRQT6fm4dwem7teFSAZ

### Cómo se instala
- **Claude** (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill** y subes el zip sin descomprimirlo. Se usa con `/find-skills`.
- **ChatGPT** (probado con Plus, app del ordenador, modo Work): en Complementos da error. Adjunta el zip en un chat y escribe «@Skill Creator crea una skill que sea una réplica exacta de find-skills». Se usa con `@Find Skills`.

## Mi editor: edita tus vídeos con Claude

Le pasas un vídeo tuyo hablando a cámara y Claude Code te lo devuelve montado para TikTok, Reels o Shorts: quita silencios, frases repetidas y tomas en falso, pone subtítulos palabra a palabra, zooms, el rótulo del gancho y carteles, todo dentro de las zonas seguras y **con tu estilo** (te lo pregunta la primera vez). Luego le pides cambios con el minuto: «en el 0:12 quita esa frase». Usa [Whisper](https://github.com/ggml-org/whisper.cpp) y [Remotion](https://www.remotion.dev); tu vídeo no se sube a ningún sitio.

| Skill | Para qué | Descarga |
|---|---|---|
| **/editar** | Edita tus vídeos verticales en tu ordenador, con tu estilo. Necesita **Claude Code** (plan Pro de Claude o superior); probado en Mac. | [mi-editor.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v4/mi-editor.zip) |

Guía con todo el paso a paso: https://claude.ai/artifact/HMKpR8mkUWcdHxuj61Vmfe

### Cómo se instala y se usa
1. Instala Claude Code: en la Terminal, `curl -fsSL https://claude.ai/install.sh | bash`, y luego escribe `claude`.
2. Descarga `mi-editor.zip`, arrástralo a Claude Code y escribe **«instala este editor»**.
3. Escribe `/editar` y arrastra tu vídeo. La primera vez te pregunta tu estilo y descarga Whisper (unos 1,5 GB).
4. Te deja `tu-video-editado.mp4` junto a tu vídeo. Pídele los cambios que quieras.

> Este no se sube en **Ajustes → Skills** de claude.ai: es para Claude Code, que es el que puede ejecutar Whisper y Remotion en tu ordenador.

Remotion es gratis para particulares y empresas de hasta 3 personas; las más grandes necesitan [su licencia](https://www.remotion.pro/license).

## Tu libro en una app: libro-a-app

Le das a Claude el título del libro que te estás leyendo (sobre todo de desarrollo personal) y te monta una app para aplicarlo cada día: una acción pequeña con racha, las ideas clave con su mapa, la herramienta del autor, tus hábitos, un diario o un chat con el libro. **No hace falta subir el libro:** Claude investiga lo que cuenta el autor, resúmenes y lectores, y solo se queda con lo que confirman al menos dos fuentes.

| Skill | Para qué | Descarga |
|---|---|---|
| **/libro-a-app** | Convierte un libro en tu app para aplicarlo cada día (probada con *Hábitos atómicos* y *Los 7 hábitos*). | [libro-a-app.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v3/libro-a-app.zip) |

Guía con todo el paso a paso: https://claude.ai/artifact/TF8F9VJ25bzDuGsmJenKGZ

### Cómo se instala y se usa
1. Descarga `libro-a-app.zip` (no lo descomprimas).
2. En Claude (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill**.
3. Escribe `/libro-a-app` y el título, por ejemplo `/libro-a-app Hábitos atómicos`, y contesta las dos preguntas.
4. **Publica la app** para que guarde tu progreso y la tengas en el móvil (guardar el progreso necesita un plan de pago de Claude).

Los iconos de la app son trazos de [Lucide](https://lucide.dev) (ISC; algunos de Feather, MIT). Sus licencias van en `NOTICE`, dentro de la carpeta.

## Mi Claude ya tiene abogado: 9 skills legales con la ley española

El paquete «Legal» de Anthropic, pensado para abogados de empresas de EE. UU., adaptado a España y la UE para particulares, autónomos y pymes. Cada skill lleva 4 fichas con 129 reglas en total, cada una con su cita literal y su enlace oficial (BOE, EUR-Lex y AEPD), comprobadas el 23-10-2026.

**No es asesoramiento jurídico ni sustituye a un abogado.** Sirve para entender un documento y saber qué preguntar antes de firmar.

| Skill | Para qué | Descarga |
|---|---|---|
| **revisar-contrato** | Revisa un contrato (de trabajo, de alquiler, con una empresa o con un cliente) cláusula a cláusula, con semáforo, el artículo de cada cosa y propuestas para negociar. | [revisar-contrato.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/revisar-contrato.zip) |
| **revisar-nda** | Criba rápida de un acuerdo de confidencialidad: si se puede firmar, qué retocar o qué no firmar. | [revisar-nda.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/revisar-nda.zip) |
| **riesgo-legal** | «¿Qué me juego si…?»: gravedad, probabilidad y cuándo hace falta un abogado. | [riesgo-legal.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/riesgo-legal.zip) |
| **cumplimiento-normativo** | Si tu web, tu newsletter o tu uso de la IA cumple el RGPD, la LSSI, las cookies, consumidores y el Reglamento de IA. | [cumplimiento-normativo.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/cumplimiento-normativo.zip) |
| **respuesta-legal** | Escritos: reclamar a una empresa, pedir la fianza, reclamar un impago, ejercer tus derechos de datos. | [respuesta-legal.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/respuesta-legal.zip) |
| **revisar-proveedor** | Qué tienes firmado con un proveedor y qué te falta (contrato de encargado, datos fuera del EEE…). | [revisar-proveedor.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/revisar-proveedor.zip) |
| **resumen-legal** | Te explica en claro un documento, una carta o un tema legal, con la fuente oficial y los plazos. | [resumen-legal.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/resumen-legal.zip) |
| **preparar-reunion** | Dosier para negociar con la empresa, un cliente o el casero, o para aprovechar la consulta con un abogado. | [preparar-reunion.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/preparar-reunion.zip) |
| **antes-de-firmar** | Último repaso antes de firmar y qué firma electrónica vale. | [antes-de-firmar.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/antes-de-firmar.zip) |

Las 9 de una vez: [las-9-skills.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/las-9-skills.zip) (este sí hay que descomprimirlo: dentro están los 9 `.zip`). Para probarlas: [contrato de trabajo de ejemplo](https://github.com/victorcorralsocial/skills-claude/releases/download/v2/contrato-trabajo-ejemplo.pdf) (inventado, con trampas).

### Cómo se instalan
1. Descarga los `.zip` de la tabla (no los descomprimas).
2. En Claude (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill**.
3. Elige los que quieras a la vez y súbelos.
4. Pásale a Claude tu contrato o tu duda («¿puedo firmar esto?», «escríbeme una reclamación…»): elige solo la skill que toca. También puedes llamarla con `/revisar-contrato`, `/riesgo-legal`…

### Ojo
- Las leyes cambian: las fichas están comprobadas a 23-10-2026. La parte de alquiler depende de dos reales decretos-ley de 2026 pendientes de convalidar (plazo hasta principios de noviembre de 2026).
- No cubren convenios colectivos concretos, derecho propio de las comunidades autónomas, jurisprudencia, impuestos ni derecho penal.
- Créditos: obra derivada del plugin [Legal de Anthropic](https://github.com/anthropics/knowledge-work-plugins/tree/main/legal) (Apache 2.0), traducida y modificada. No es un producto de Anthropic ni está respaldada por Anthropic. Su licencia y su aviso van dentro de cada carpeta.

## Que te dure Claude: 3 skills para gastar menos límite

| Skill | Para qué | Descarga |
|---|---|---|
| **/traspaso** | Resume un chat largo en un bloque para seguir en un chat nuevo sin perder nada. | [traspaso.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v1/traspaso.zip) |
| **/pdf-ligero** | Convierte un PDF en un texto (.md) limpio y fiel para guardarlo en un Proyecto y no volver a subir el PDF. | [pdf-ligero.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v1/pdf-ligero.zip) |
| **/cavernicola** | Claude contesta con lo justo: sin saludos, sin relleno, con todos los datos. | [cavernicola.zip](https://github.com/victorcorralsocial/skills-claude/releases/download/v1/cavernicola.zip) |

### Cómo se instalan
1. Descarga los tres `.zip` de la tabla (no los descomprimas).
2. En Claude (web o app del ordenador): **Ajustes → Skills → Añadir → Subir una Skill**.
3. Elige los tres a la vez y pulsa **Subir 3 Skills**.
4. Escribe `/traspaso`, `/pdf-ligero` o `/cavernicola` en cualquier chat.

Si no te aparece "Skills", activa la ejecución de código en **Ajustes → Capacidades**.

> No uses el botón verde "Code → Download ZIP" de esta página: descarga el repositorio entero y Claude no lo acepta como skill. Usa los enlaces de la tabla.

### Créditos
`/cavernicola` está basada en la skill `ultracave` de Julius Brussee ([caveman](https://github.com/JuliusBrussee/caveman), licencia Apache 2.0), traducida al español y ajustada. Su licencia y su aviso van dentro de su carpeta.

— Víctor

# Créditos

Escudo es una skill propia, en español, escrita desde cero en diciembre de 2026. Las ideas de qué buscar y cómo ordenar la revisión vienen de herramientas abiertas que se leyeron enteras antes de empezar (no se copia su código):

- **Sentry · skill-scanner** (Apache-2.0): https://github.com/getsentry/skills — las fases de la revisión, las comprobaciones propias de Claude Code (`hooks`, comandos `!`, configuración de Claude) y la idea de distinguir una skill que *describe* ataques de una que *ataca*.
- **Cisco AI Defense · skill-scanner** (Apache-2.0): https://github.com/cisco-ai-defense/skill-scanner — la lista de categorías de amenazas y muchos de los patrones (descargar y ejecutar, robo de credenciales, ofuscación, caracteres invisibles, destinos típicos de datos robados).
- **Trail of Bits**, «The sorry state of skill distribution» (03-06-2026): recorrer todos los archivos sin recortar nada y tratar como sospechoso lo que no se puede leer.

Los casos de ataques reales que se citan están en `referencias/ataques-conocidos.md`, cada uno con su fuente.

Escudo no garantiza nada al 100 %: ninguna herramienta lo hace. Úsala como una segunda opinión y quédate con skills de fuentes que conozcas.

#!/usr/bin/env python3
"""Escudo · informe.py

Convierte revision-escudo/veredictos.json en un informe de una página (informe-escudo.html, junto al JSON)
y escribe el resumen en la terminal.

Uso: python3 -I informe.py <ruta/veredictos.json>

Solo lee el JSON y escribe el HTML. No usa internet ni ejecuta nada.
"""
import html
import json
import os
import sys

ETIQ = {
    "no_instalar": ("⛔", "NO INSTALAR", "#ff5d5d", "#3a1414"),
    "cuidado": ("⚠️", "INSTALAR CON CUIDADO", "#ffb347", "#3a2a10"),
    "instalar": ("✅", "INSTALAR", "#4cd987", "#0f3020"),
}
ORDEN = {"no_instalar": 0, "cuidado": 1, "instalar": 2}
AVISO = ("Esta revisión reduce mucho el riesgo, pero no es una garantía al 100 %: una skill puede cambiar en la "
         "siguiente versión. Instala solo de fuentes que conozcas y vuelve a revisarla si se actualiza.")


def e(s):
    return html.escape(str(s or ""))


def tarjeta(s):
    ico, txt, color, fondo = ETIQ.get(s.get("veredicto"), ETIQ["cuidado"])
    hall = ""
    for h in s.get("hallazgos") or []:
        g = h.get("gravedad", "media")
        hall += (f'<li class="g-{e(g)}"><span class="que">{e(h.get("que"))}</span>'
                 f'<span class="donde">{e(h.get("donde"))}</span>'
                 + (f'<code>{e(h.get("cita"))}</code>' if h.get("cita") else "") + "</li>")
    return f"""<section class="t" style="--c:{color};--f:{fondo}">
<div class="cab"><span class="v">{ico} {txt}</span><h2>{e(s.get("nombre"))}</h2></div>
<p class="parece"><b>Parece:</b> {e(s.get("parece"))}</p>
<p class="verdad"><b>{'Pero' if s.get('veredicto') != 'instalar' else 'De verdad'}:</b> {e(s.get("de_verdad"))}</p>
{f'<ul class="h">{hall}</ul>' if hall else ''}
<p class="hacer"><b>Qué hacer:</b> {e(s.get("que_hacer"))}</p>
</section>"""


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    ruta = sys.argv[1]
    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    skills = d.get("skills", [])
    n = {k: sum(1 for s in skills if s.get("veredicto") == k) for k in ETIQ}
    cuerpo = "\n".join(tarjeta(s) for s in skills)
    doc = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Escudo · revisión de {len(skills)} skills</title>
<style>
:root{{color-scheme:dark}}
body{{margin:0;background:#0d0f12;color:#e8eaed;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:28px 18px 60px}}
h1{{font-size:26px;margin:0 0 4px}} .sub{{color:#9aa0a6;margin:0 0 18px}}
.res{{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 22px}}
.res span{{padding:8px 12px;border-radius:10px;background:#171a1f;font-weight:600}}
.t{{background:var(--f);border:1px solid var(--c);border-left:6px solid var(--c);border-radius:14px;padding:16px 18px;margin:0 0 16px}}
.cab{{display:flex;flex-direction:column;gap:2px}}
.v{{color:var(--c);font-weight:800;letter-spacing:.04em;font-size:14px}}
h2{{margin:0;font-size:21px;font-family:ui-monospace,Menlo,monospace}}
p{{margin:8px 0}} b{{color:#fff}}
ul.h{{margin:10px 0;padding-left:18px}} ul.h li{{margin:0 0 10px}}
.que{{display:block}} .donde{{display:block;color:#9aa0a6;font:13px ui-monospace,Menlo,monospace}}
code{{display:block;white-space:pre-wrap;word-break:break-word;background:#0006;border-radius:8px;padding:6px 8px;margin-top:4px;font:13px ui-monospace,Menlo,monospace;color:#ffd7a8}}
.g-alta .que::before{{content:"● ";color:#ff5d5d}} .g-media .que::before{{content:"● ";color:#ffb347}} .g-baja .que::before{{content:"● ";color:#9aa0a6}}
.aviso{{margin-top:26px;padding:14px 16px;border-radius:12px;background:#171a1f;color:#c9cdd2;font-size:14px}}
</style></head><body><main>
<h1>🛡️ Escudo · revisión de seguridad</h1>
<p class="sub">{len(skills)} skills revisadas sin ejecutar nada · {e(d.get("fecha"))}</p>
<div class="res"><span style="color:#ff5d5d">⛔ {n['no_instalar']} no instalar</span><span style="color:#ffb347">⚠️ {n['cuidado']} con cuidado</span><span style="color:#4cd987">✅ {n['instalar']} instalar</span></div>
{cuerpo}
<p class="aviso">{e(AVISO)}</p>
</main></body></html>"""
    salida = os.path.join(os.path.dirname(os.path.abspath(ruta)), "informe-escudo.html")
    with open(salida, "w", encoding="utf-8") as f:
        f.write(doc)
    for s in sorted(skills, key=lambda s: ORDEN.get(s.get("veredicto"), 1)):
        ico, txt, *_ = ETIQ.get(s.get("veredicto"), ETIQ["cuidado"])
        print(f"{ico} {txt} · {s.get('nombre')}")
    print(f"\nInforme: {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

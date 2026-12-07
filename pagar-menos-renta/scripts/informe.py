#!/usr/bin/env python3
"""Informe de la revisión de la renta (España): datos.json → HTML → PDF de 6 páginas.

Solo usa la biblioteca estándar de Python. Para el PDF busca Chrome, Edge, Brave o
Chromium y les pide que impriman el HTML. Si no encuentra ninguno, deja el HTML:
se abre en el navegador y Imprimir → Guardar como PDF.

Uso:
  python3 informe.py datos.json                 # crea informe-renta.html y .pdf al lado
  python3 informe.py datos.json salida.pdf
El formato de datos.json está en referencias/formato-datos.md.
"""
import html
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERDE, AMBAR, ROJO = "#1f9e7a", "#e3a008", "#d1495b"
TINTA, SUAVE, LINEA, FONDO, ACENTO, AZUL = "#1b2a35", "#5d6b78", "#dfe4e8", "#f4f6f8", "#1f8a5b", "#2f5d8a"


def e(x):
    return html.escape("" if x is None else str(x))


def corta(x, n):
    x = "" if x is None else str(x)
    return x if len(x) <= n else x[: n - 1].rstrip() + "…"


def numero(n):
    try:
        return float(n)
    except (TypeError, ValueError):
        return None


def euros(n, dec=0):
    v = numero(n)
    if v is None:
        return "—" if n in (None, "") else e(n)
    s = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def chip(txt, col):
    return f'<span class="chip" style="background:{col}">{e(txt)}</span>'


def color_tipo(t):
    t = (t or "").lower()
    return VERDE if t.startswith("seguro") else AMBAR if t.startswith("posible") else SUAVE


def fecha_corta(x):
    """Solo la fecha (dd-mm-aaaa) aunque el campo traiga una explicación."""
    import re
    m = re.search(r"\d{1,2}-\d{1,2}-\d{4}", str(x or ""))
    return m.group(0) if m else corta(x, 14)


def resultado_txt(r):
    v = numero(r)
    if v is None:
        return "—"
    return f"{euros(abs(v))} {'a pagar' if v > 0 else 'a devolver'}"


CSS = f"""
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{ font-family: -apple-system, "Helvetica Neue", "Segoe UI", Roboto, Arial, sans-serif; color: {TINTA};
       -webkit-print-color-adjust: exact; print-color-adjust: exact; background: #fff; }}
.pag {{ width: 210mm; height: 297mm; padding: 15mm 16mm 13mm; position: relative; overflow: hidden; page-break-after: always; }}
.pag:last-child {{ page-break-after: auto; }}
.cab {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid {TINTA};
        padding-bottom: 6px; margin-bottom: 14px; font-size: 11px; color: {SUAVE}; letter-spacing: .04em; text-transform: uppercase; }}
.cab b {{ color: {TINTA}; }}
.pie {{ position: absolute; bottom: 8mm; left: 16mm; right: 16mm; font-size: 8.5px; color: {SUAVE};
        border-top: 1px solid {LINEA}; padding-top: 5px; display: flex; justify-content: space-between; gap: 24px; }}
h1 {{ font-size: 30px; margin: 0 0 6px; line-height: 1.1; }}
h2 {{ font-size: 20px; margin: 0 0 10px; }}
h3 {{ font-size: 12.5px; margin: 13px 0 6px; text-transform: uppercase; letter-spacing: .05em; color: {SUAVE}; }}
p, li {{ font-size: 11.5px; line-height: 1.45; }}
.portada {{ background: linear-gradient(160deg, #13261f 0%, #1d4a3a 60%, #2a7a5c 100%); color: #fff; }}
.portada .cab {{ border-color: rgba(255,255,255,.5); color: rgba(255,255,255,.75); }}
.portada .cab b {{ color: #fff; }}
.portada .pie {{ color: rgba(255,255,255,.7); border-color: rgba(255,255,255,.25); }}
.tarjeta {{ background: #fff; color: {TINTA}; border-radius: 16px; padding: 18px 22px; }}
.gris {{ background: {FONDO}; border-radius: 12px; padding: 10px 14px; }}
.chip {{ display: inline-block; padding: 1px 7px; border-radius: 999px; font-weight: 700; font-size: 9.5px; color: #fff; white-space: nowrap; }}
.fila {{ display: flex; gap: 12px; }}
.fila > * {{ flex: 1; }}
.dato {{ background: {FONDO}; border-radius: 10px; padding: 9px 12px; color: {TINTA}; }}
.dato small {{ display: block; font-size: 10px; color: {SUAVE}; text-transform: uppercase; letter-spacing: .04em; }}
.dato b {{ font-size: 17px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
th {{ background: {TINTA}; color: #fff; text-align: left; padding: 5px 6px; font-weight: 600; }}
td {{ padding: 4px 6px; border-bottom: 1px solid {LINEA}; vertical-align: top; }}
tr:nth-child(even) td {{ background: {FONDO}; }}
td.n, th.n {{ text-align: right; white-space: nowrap; }}
.aviso {{ font-size: 10px; color: {SUAVE}; border-left: 3px solid {ACENTO}; padding: 6px 10px; background: #fbf3f1; border-radius: 0 8px 8px 0; }}
.msg {{ border: 1px solid {LINEA}; border-radius: 10px; padding: 8px 11px; margin-bottom: 7px; font-size: 10px; line-height: 1.4; white-space: pre-wrap; }}
.msg b {{ font-size: 10.5px; }}
ul, ol {{ margin: 4px 0 0; padding-left: 18px; }}
a {{ color: {AZUL}; text-decoration: none; }}
"""

GRUPOS = {3: ("Planes de pensiones", ("pensiones",)),
          4: ("Inversiones: ganancias y pérdidas", ("inversiones",)),
          5: ("Vivienda, familia, donativos y tu comunidad", ("vivienda", "familia", "comunidad", "donativos"))}


def cabecera(d, pagina, total=6):
    return (f'<div class="cab"><span><b>Renta 2026 · antes del 31-12</b> · {e(corta(d.get("hogar"), 48))}</span>'
            f'<span>{e(d.get("fecha"))} · {pagina}/{total}</span></div>')


def pie():
    return ('<div class="pie"><span>Revisión orientativa hecha con IA con la ley publicada (BOE, Agencia Tributaria). '
            'No sustituye a un asesor fiscal. Las cifras son estimaciones con los datos de los papeles; tú decides y lo haces tú.</span><span>Hecho con Claude</span></div>')


def barras_personas(ps, ancho=640):
    ps = [p for p in ps if numero(p.get("impuesto_antes")) is not None]
    if not ps:
        return ""
    tope = max(numero(p.get("impuesto_antes")) or 0 for p in ps) or 1
    alto, filas = 52, ""
    for i, p in enumerate(ps):
        y = i * alto
        a, b = numero(p.get("impuesto_antes")) or 0, numero(p.get("impuesto_despues")) or 0
        wa, wb = (ancho - 300) * a / tope, (ancho - 300) * b / tope
        filas += (f'<text x="0" y="{y+18}" font-size="13" font-weight="700" fill="{TINTA}">{e(corta(p.get("etiqueta"), 22))}</text>'
                  f'<text x="0" y="{y+34}" font-size="10" fill="{SUAVE}">IRPF 2026</text>'
                  f'<rect x="170" y="{y+6}" width="{wa:.1f}" height="16" rx="4" fill="{LINEA}"/>'
                  f'<rect x="170" y="{y+26}" width="{wb:.1f}" height="16" rx="4" fill="{ACENTO}"/>'
                  f'<text x="{ancho-4}" y="{y+19}" text-anchor="end" font-size="11" fill="{SUAVE}">sin hacer nada {euros(a)}</text>'
                  f'<text x="{ancho-4}" y="{y+39}" text-anchor="end" font-size="13" font-weight="800" fill="{ACENTO}">haciéndolo {euros(b)}</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(ps)}" width="100%">{filas}</svg>'


def pagina_portada(d):
    a31 = numero(d.get("ahorro_antes_31")) or 0
    seguro = numero(d.get("ahorro_antes_31_seguro"))
    abril = numero(d.get("ahorro_abril")) or 0
    futuro = numero(d.get("ahorro_futuro")) or 0
    n = len([m for m in d.get("medidas", []) if (numero(m.get("ahorro")) or 0) > 0 or (numero(m.get("ahorro_futuro")) or 0) > 0])
    chips = "".join(f'<div class="dato"><small>{e(p.get("etiqueta"))}</small><b style="font-size:14px">{e(resultado_txt(p.get("resultado_antes")))}</b>'
                    f'<br><span style="color:{ACENTO};font-weight:800">→ {e(resultado_txt(p.get("resultado_despues")))}</span></div>'
                    for p in d.get("personas", [])[:4])
    extra = f'<div class="dato"><small>Y en el futuro</small><b>{euros(futuro)}</b></div>' if futuro else ""
    return f"""<section class="pag portada">{cabecera(d,1)}
<div style="margin-top:18mm">
  <div style="font-size:13px;letter-spacing:.12em;text-transform:uppercase;opacity:.8">Tu renta de 2026 · se decide antes del 31 de diciembre</div>
  <h1 style="font-size:34px;margin-top:8px">Lo que puedes pagar de menos</h1>
  <div style="font-size:15px;opacity:.85">{e(d.get("hogar"))} · {n} cosas que hacer</div>
</div>
<div class="tarjeta" style="margin-top:12mm">
  <div style="font-size:13px;color:{SUAVE};text-transform:uppercase;letter-spacing:.06em">Pagas de menos si lo haces antes del 31-12</div>
  <div style="font-size:64px;font-weight:900;color:{ACENTO};line-height:1.05">{euros(a31)}</div>
  <div class="fila" style="margin-top:10px">
    <div class="dato"><small>Seguro (solo depende de hacerlo)</small><b>{euros(seguro if seguro is not None else a31)}</b></div>
    <div class="dato"><small>Y en abril, metiendo lo ya pagado</small><b>{euros(abril)}</b></div>
    <div class="dato"><small>Impuesto del hogar</small><b>{euros(d.get("impuesto_sin_hacer_nada"))} → {euros(d.get("impuesto_haciendolo"))}</b></div>
    {extra}
  </div>
  <p style="font-size:15px;line-height:1.45;margin:14px 0 0"><b>{e(d.get("frase",""))}</b></p>
</div>
<div class="fila" style="margin-top:8mm;flex-wrap:wrap">{chips}</div>
<p style="margin-top:7mm;font-size:12px;opacity:.85">5 revisiones hechas a la vez por 5 agentes de Claude: planes de pensiones, inversiones, vivienda y obras,
familia y donativos, y las deducciones de tu comunidad. Cada euro, calculado con la escala estatal y la de tu comunidad (con la medida y sin ella).</p>
{pie()}</section>"""


def pagina_resumen(d):
    claves = "".join(f"<li>{e(x)}</li>" for x in d.get("claves", []))
    ms = sorted(d.get("medidas", []), key=lambda m: -((numero(m.get("ahorro")) or 0) + (numero(m.get("ahorro_futuro")) or 0)))
    filas = "".join(f"<tr><td><b>{e(corta(m.get('que'), 70))}</b><br><span style='color:{SUAVE}'>{e(m.get('persona'))} · {e(m.get('cuando'))}</span></td>"
                    f"<td>{chip(m.get('tipo') or '—', color_tipo(m.get('tipo')))}</td><td class='n'>{e(fecha_corta(m.get('fecha_limite')))}</td>"
                    f"<td class='n'><b style='color:{ACENTO}'>{euros(m.get('ahorro')) if (numero(m.get('ahorro')) or 0) > 0 else ('futuro ' + euros(m.get('ahorro_futuro')) if numero(m.get('ahorro_futuro')) else '—')}</b></td></tr>"
                    for m in ms[:11])
    cal = "".join(f"<tr><td class='n'><b>{e(c.get('fecha'))}</b></td><td>{e(c.get('que'))}</td></tr>" for c in d.get("calendario", [])[:7])
    sup_txt = str(d.get("supuestos") or "").strip()
    if sup_txt.lower().startswith("he supuesto"):
        sup_txt = sup_txt.split(":", 1)[-1].strip()
    sup = f'<div class="aviso" style="margin-top:8px"><b>He supuesto:</b> {e(sup_txt)}</div>' if sup_txt else ""
    return f"""<section class="pag">{cabecera(d,2)}
<h2>Resumen</h2>
<div class="gris"><ul>{claves}</ul></div>
<h3>Cada persona: el impuesto sin hacer nada y haciéndolo</h3>
{barras_personas(d.get("personas", []))}
<h3>Lo que hay que hacer, de más a menos</h3>
<table><tr><th>Qué</th><th>Tipo</th><th class='n'>Antes de</th><th class='n'>Pagas de menos</th></tr>{filas}</table>
<h3>Calendario</h3>
<table>{cal}</table>
{sup}
{pie()}</section>"""


def pagina_grupo(d, num_pag):
    titulo, grupos = GRUPOS[num_pag]
    hs = [m for m in d.get("medidas", []) if (m.get("grupo") or "") in grupos]
    hs.sort(key=lambda m: -((numero(m.get("ahorro")) or 0) + (numero(m.get("ahorro_futuro")) or 0)))
    filas = ""
    for m in hs[:7]:
        fut = f"<br><span style='color:{SUAVE};font-size:9px'>+ {euros(m.get('ahorro_futuro'))} en el futuro</span>" if numero(m.get("ahorro_futuro")) else ""
        filas += (f"<tr><td style='width:46%'><b>{e(m.get('que'))}</b> <span style='color:{SUAVE}'>({e(m.get('persona'))})</span>"
                  f"<br><span style='color:{SUAVE}'>{e(corta(m.get('como'), 190))}</span>"
                  + (f"<br><span style='color:{ROJO};font-size:9.5px'>Ojo: {e(corta(m.get('otra_cara'), 150))}</span>" if m.get("otra_cara") else "") +
                  f"</td><td>{chip(m.get('tipo') or '—', color_tipo(m.get('tipo')))}<br><span style='color:{SUAVE};font-size:9px'>{e(m.get('cuando') or '')}<br>{e(fecha_corta(m.get('fecha_limite')))}</span></td>"
                  f"<td style='width:22%'>{e(corta(m.get('norma'), 90))}</td>"
                  f"<td class='n'><b style='color:{ACENTO}'>{euros(m.get('ahorro')) if (numero(m.get('ahorro')) or 0) > 0 else '—'}</b>{fut}</td></tr>")
    if not hs:
        filas = f"<tr><td colspan='4' style='color:{SUAVE}'>Aquí no hay nada que hacer con estos papeles.</td></tr>"
    suma = sum(numero(m.get("ahorro")) or 0 for m in hs)
    noap = ""
    if num_pag == 5 and d.get("no_aplica"):
        noap = ("<h3>Lo que no te toca (y por qué)</h3><table>" +
                "".join(f"<tr><td style='width:38%'><b>{e(corta(x.get('que'), 80))}</b></td><td>{e(corta(x.get('por_que'), 170))}</td></tr>" for x in d["no_aplica"][:9]) +
                "</table>")
    return f"""<section class="pag">{cabecera(d,num_pag)}
<h2>{e(titulo)}</h2>
<div class="fila" style="margin-bottom:10px"><div class="dato"><small>Cosas que hacer</small><b>{len(hs)}</b></div>
<div class="dato"><small>Pagas de menos</small><b style="color:{ACENTO}">{euros(suma)}</b></div></div>
<table><tr><th>Qué hacer</th><th>Tipo</th><th>La norma</th><th class='n'>Pagas de menos</th></tr>{filas}</table>
{noap}
{pie()}</section>"""


def pagina_final(d):
    msgs = "".join(f'<div class="msg"><b>{e(m.get("para"))}</b> · {e(m.get("canal",""))}<br><i>{e(m.get("asunto",""))}</i>\n{e(corta(m.get("texto"), 560))}</div>'
                   for m in d.get("pasos", [])[:5])

    def dominio(u):
        return u.split("//")[-1].split("/")[0].replace("www.", "") if u else ""
    fuentes = "".join(f"<li>{e(corta(x.get('nombre'), 70))}{(' · <a href=\"'+e(x['enlace'])+'\">'+e(dominio(x['enlace']))+'</a>') if x.get('enlace') else ''}</li>" for x in d.get("fuentes", [])[:14])
    return f"""<section class="pag">{cabecera(d,6)}
<h2>Los pasos, listos para mandar</h2>
{msgs}
<div class="aviso"><b>La otra cara.</b> Un plan de pensiones no regala el impuesto: lo aplaza (al rescatarlo tributa como sueldo) y el dinero queda dentro años. Vender en pérdidas no recupera lo perdido: solo hace que Hacienda lo cuente. No compres ni gastes nada solo para desgravar.</div>
<h3>Fuentes</h3>
<ul style="font-size:8.6px;line-height:1.3;columns:2;column-gap:18px;margin-bottom:0">{fuentes}</ul>
{pie()}</section>"""


def construir_html(d):
    paginas = [pagina_portada(d), pagina_resumen(d), pagina_grupo(d, 3), pagina_grupo(d, 4), pagina_grupo(d, 5), pagina_final(d)]
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Renta 2026 · {e(d.get("hogar"))}</title>'
            f"<style>{CSS}</style></head><body>{''.join(paginas)}</body></html>")


def buscar_navegador():
    candidatos = []
    sistema = platform.system()
    if sistema == "Darwin":
        candidatos += [f"/Applications/{a}.app/Contents/MacOS/{a}" for a in
                       ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium")]
    elif sistema == "Windows":
        for base in (os.environ.get("PROGRAMFILES", r"C:\Program Files"), os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                     os.environ.get("LOCALAPPDATA", "")):
            candidatos += [os.path.join(base, r"Google\Chrome\Application\chrome.exe"),
                           os.path.join(base, r"Microsoft\Edge\Application\msedge.exe"),
                           os.path.join(base, r"BraveSoftware\Brave-Browser\Application\brave.exe")]
    for nombre in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser", "chrome", "msedge"):
        ruta = shutil.which(nombre)
        if ruta:
            candidatos.append(ruta)
    return next((c for c in candidatos if c and os.path.exists(c)), None)


def a_pdf(html_path, pdf_path):
    nav = buscar_navegador()
    if not nav:
        return False, "No he encontrado Chrome, Edge, Brave ni Chromium."
    with tempfile.TemporaryDirectory() as perfil:
        cmd = [nav, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               f"--user-data-dir={perfil}", "--no-pdf-header-footer", "--print-to-pdf-no-header",
               f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()]
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        except subprocess.TimeoutExpired:
            return False, "El navegador tardó demasiado."
    ok = os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 5000
    return ok, nav


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    datos = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pdf = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).with_name("informe-renta.pdf")
    html_path = pdf.with_suffix(".html")
    html_path.write_text(construir_html(datos), encoding="utf-8")
    ok, info = a_pdf(str(html_path), str(pdf))
    if ok:
        print(f"PDF: {pdf}\nHTML: {html_path}")
    else:
        print(f"HTML: {html_path}\nNo he podido crear el PDF ({info}). Abre el HTML en el navegador y usa Imprimir → Guardar como PDF.")


if __name__ == "__main__":
    main()

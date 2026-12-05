#!/usr/bin/env python3
"""Informe de revisión de un presupuesto de reforma (España): datos.json → HTML → PDF de 6 páginas.

Solo usa la biblioteca estándar de Python. Para el PDF busca Chrome, Edge, Brave o
Chromium y les pide que impriman el HTML. Si no encuentra ninguno, deja el HTML:
se abre en el navegador y Imprimir → Guardar como PDF.

Uso:
  python3 informe.py datos.json                 # crea informe-presupuesto.html y .pdf al lado
  python3 informe.py datos.json salida.pdf
El formato de datos.json está en referencias/formato-datos.md.
"""
import html
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERDE, AMBAR, ROJO = "#1f9e7a", "#e3a008", "#d1495b"
TINTA, SUAVE, LINEA, FONDO, ACENTO, AZUL = "#1b2a35", "#5d6b78", "#dfe4e8", "#f4f6f8", "#c8553d", "#2f5d8a"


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


def num(n, dec=0):
    v = numero(n)
    if v is None:
        return "—" if n in (None, "") else e(n)
    return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def color(nota):
    v = numero(nota)
    if v is None:
        return SUAVE
    return VERDE if v >= 75 else AMBAR if v >= 50 else ROJO


def color_veredicto(v):
    v = (v or "").lower()
    return ROJO if "muy" in v else AMBAR if "caro" in v else (AZUL if "barato" in v else VERDE if "bien" in v else SUAVE)


def color_estado(s):
    s = (s or "").lower()
    return VERDE if s.startswith(("bien", "sí", "si")) else ROJO if s.startswith(("falta", "no")) and "se sabe" not in s else AMBAR


def chip(txt, col):
    return f'<span class="chip" style="background:{col}">{e(txt)}</span>'


# ---------- gráficos SVG ----------

def medidor(nota, tam=260):
    nota = max(0, min(100, numero(nota) or 0))
    r, cx, cy, g = tam * 0.38, tam / 2, tam * 0.55, tam * 0.075

    def punto(v):
        ang = math.pi * (1 - v / 100)
        return cx + r * math.cos(ang), cy - r * math.sin(ang)

    x0, y0 = punto(0)
    x1, y1 = punto(100)
    xn, yn = punto(nota)
    fondo = f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{LINEA}" stroke-width="{g}" stroke-linecap="round"/>'
    arco = "" if nota <= 0 else f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 0 1 {xn:.1f},{yn:.1f}" fill="none" stroke="{color(nota)}" stroke-width="{g}" stroke-linecap="round"/>'
    return (f'<svg viewBox="0 0 {tam} {tam*0.68:.0f}" width="{tam}" height="{tam*0.68:.0f}">{fondo}{arco}'
            f'<text x="{cx}" y="{cy-4}" text-anchor="middle" font-size="{tam*0.25:.0f}" font-weight="800" fill="{TINTA}">{nota:.0f}</text>'
            f'<text x="{cx}" y="{cy+tam*0.09:.0f}" text-anchor="middle" font-size="{tam*0.06:.0f}" fill="{SUAVE}">de 100</text></svg>')


def barras_notas(items, ancho=640):
    filas, alto = "", 46
    for i, it in enumerate(items):
        y = i * alto
        n = max(0, min(100, numero(it.get("nota")) or 0))
        w = (ancho - 250) * n / 100
        filas += (f'<text x="0" y="{y+20}" font-size="14" font-weight="600" fill="{TINTA}">{e(it.get("nombre"))}</text>'
                  f'<text x="0" y="{y+37}" font-size="11" fill="{SUAVE}">Pesa un {e(it.get("peso"))} %</text>'
                  f'<rect x="200" y="{y+10}" width="{ancho-250}" height="18" rx="9" fill="{LINEA}"/>'
                  f'<rect x="200" y="{y+10}" width="{w:.1f}" height="18" rx="9" fill="{color(n)}"/>'
                  f'<text x="{ancho-4}" y="{y+25}" text-anchor="end" font-size="15" font-weight="800" fill="{color(n)}">{n:.0f}</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(items)}" width="100%">{filas}</svg>'


def barra_pedido(pedido, deberia, ancho=640):
    """Rango de lo que debería costar frente a lo que piden."""
    vmin, vmax, p = numero(deberia.get("min")), numero(deberia.get("max")), numero(pedido)
    if vmin is None or vmax is None:
        return ""
    lo = min(vmin, p or vmin) * 0.9
    hi = max(vmax, p or vmax) * 1.06
    x = lambda v: 20 + (ancho - 40) * (v - lo) / (hi - lo)
    svg = (f'<rect x="20" y="44" width="{ancho-40}" height="12" rx="6" fill="{LINEA}"/>'
           f'<rect x="{x(vmin):.1f}" y="40" width="{max(4, x(vmax)-x(vmin)):.1f}" height="20" rx="10" fill="{VERDE}" opacity="0.85"/>'
           f'<text x="{(x(vmin)+x(vmax))/2:.1f}" y="28" text-anchor="middle" font-size="13" font-weight="800" fill="{VERDE}">Lo razonable</text>'
           f'<text x="{x(vmin):.1f}" y="80" text-anchor="middle" font-size="11" fill="{SUAVE}">{euros(vmin)}</text>'
           f'<text x="{x(vmax):.1f}" y="80" text-anchor="middle" font-size="11" fill="{SUAVE}">{euros(vmax)}</text>')
    if p:
        svg += (f'<polygon points="{x(p)-8:.1f},100 {x(p)+8:.1f},100 {x(p):.1f},88" fill="{ACENTO}"/>'
                f'<text x="{min(max(x(p), 90), ancho-90):.1f}" y="116" text-anchor="middle" font-size="12.5" font-weight="800" fill="{ACENTO}">Te piden {euros(p)}</text>')
    return f'<svg viewBox="0 0 {ancho} 122" width="100%">{svg}</svg>'


def mini_barra(pct):
    v = numero(pct)
    if v is None:
        return "—"
    w = min(34, abs(v) * 34 / 80)
    col = ROJO if v > 40 else AMBAR if v > 15 else (AZUL if v < -20 else VERDE)
    signo = "+" if v > 0 else ""
    return (f'<span style="display:inline-block;width:{w:.0f}px;height:8px;border-radius:4px;background:{col};margin-right:4px;vertical-align:middle"></span>'
            f'<b style="color:{col}">{signo}{num(v)} %</b>')


# ---------- páginas ----------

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
.portada {{ background: linear-gradient(160deg, #1b2a35 0%, #24414f 60%, #2f6a6a 100%); color: #fff; }}
.portada .cab {{ border-color: rgba(255,255,255,.5); color: rgba(255,255,255,.75); }}
.portada .cab b {{ color: #fff; }}
.portada .dato {{ color: {TINTA}; }}
.portada .pie {{ color: rgba(255,255,255,.7); border-color: rgba(255,255,255,.25); }}
.tarjeta {{ background: #fff; color: {TINTA}; border-radius: 16px; padding: 18px 22px; }}
.gris {{ background: {FONDO}; border-radius: 12px; padding: 10px 14px; }}
.sello {{ display: inline-block; padding: 7px 16px; border-radius: 999px; font-weight: 800; font-size: 15px; color: #fff; letter-spacing: .04em; }}
.chip {{ display: inline-block; padding: 1px 7px; border-radius: 999px; font-weight: 700; font-size: 9.5px; color: #fff; white-space: nowrap; }}
.fila {{ display: flex; gap: 12px; }}
.fila > * {{ flex: 1; }}
.dato {{ background: {FONDO}; border-radius: 10px; padding: 9px 12px; }}
.dato small {{ display: block; font-size: 10px; color: {SUAVE}; text-transform: uppercase; letter-spacing: .04em; }}
.dato b {{ font-size: 17px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
th {{ background: {TINTA}; color: #fff; text-align: left; padding: 5px 6px; font-weight: 600; }}
td {{ padding: 4px 6px; border-bottom: 1px solid {LINEA}; vertical-align: top; }}
tr:nth-child(even) td {{ background: {FONDO}; }}
td.n, th.n {{ text-align: right; white-space: nowrap; }}
.aviso {{ font-size: 10px; color: {SUAVE}; border-left: 3px solid {ACENTO}; padding: 6px 10px; background: #fbf3f1; border-radius: 0 8px 8px 0; }}
.caja-roja {{ border: 2px solid {ACENTO}; border-radius: 12px; padding: 10px 14px; }}
ul, ol {{ margin: 4px 0 0; padding-left: 18px; }}
a {{ color: {AZUL}; text-decoration: none; }}
.tp td:last-child, .tp td:nth-child(6) {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.tp .chip {{ max-width: 100%; overflow: hidden; text-overflow: ellipsis; vertical-align: middle; }}
"""


def cabecera(d, pagina, total=6):
    return (f'<div class="cab"><span><b>Revisión de presupuesto</b> · {e(d.get("empresa_corta") or d.get("empresa"))}</span>'
            f'<span>{e(d.get("fecha"))} · {pagina}/{total}</span></div>')


def pie():
    return ('<div class="pie"><span>Revisión orientativa hecha con IA a partir del presupuesto y de precios de referencia públicos. '
            'No sustituye a un aparejador, un arquitecto técnico ni un abogado.</span><span>Hecho con Claude</span></div>')


def pagina_portada(d):
    nota = d.get("nota", 0)
    p, dc = d.get("pedido", {}), d.get("deberia_costar", {})
    sello = f'<span class="sello" style="background:{color(nota)}">{e(d.get("veredicto",""))}</span>' if d.get("veredicto") else ""
    faltas = d.get("faltas", [])
    fmin = sum(numero(f.get("min")) or 0 for f in faltas)
    fmax = sum(numero(f.get("max")) or 0 for f in faltas)
    adel = f'{num(p.get("adelanto_pct"))} % · {euros(p.get("adelanto"))}' if p.get("adelanto_pct") else "—"
    datos = "".join(f'<div class="dato"><small>{e(k)}</small><b>{v}</b></div>' for k, v in [
        ("Te piden", euros(p.get("total"))),
        ("IVA aplicado", f'{num(p.get("iva_pct"))} %' if p.get("iva_pct") not in (None, "") else "—"),
        ("Adelanto que piden", adel),
        ("Lo que falta (sin IVA)", f"{euros(fmin)} – {euros(fmax)}" if faltas else "—"),
    ])
    return f"""<section class="pag portada">{cabecera(d,1)}
<div style="margin-top:22mm">
  <div style="font-size:13px;letter-spacing:.12em;text-transform:uppercase;opacity:.8">Revisión de presupuesto</div>
  <h1 style="font-size:36px;margin-top:8px">{e(d.get("obra"))}</h1>
  <div style="font-size:15px;opacity:.85">{e(d.get("empresa"))} · {e(d.get("lugar",""))} · n.º {e(d.get("numero",""))} ({e(d.get("fecha_presupuesto",""))})</div>
</div>
<div class="tarjeta" style="margin-top:16mm;display:flex;gap:22px;align-items:center">
  <div style="text-align:center">{medidor(nota)}<div style="font-size:12px;color:{SUAVE};margin-top:-6px">Nota del presupuesto</div></div>
  <div style="flex:1">
    {sello}
    <p style="font-size:15px;line-height:1.45;margin:12px 0 10px"><b>{e(d.get("frase",""))}</b></p>
    <div style="font-size:12px;color:{SUAVE}">Debería costar</div>
    <div style="font-size:26px;font-weight:800">{euros(dc.get("min"))} – {euros(dc.get("max"))}</div>
    <div style="font-size:11.5px;color:{SUAVE}">{e(dc.get("nota",""))}</div>
  </div>
</div>
<div class="fila" style="margin-top:8mm">{datos}</div>
<p style="margin-top:8mm;font-size:12px;opacity:.85">5 revisiones hechas a la vez por 5 agentes de Claude: los precios partida a partida, lo que falta,
el IVA y los papeles, las condiciones y la empresa. Con precios de referencia públicos (Generador de Precios de CYPE y guías de precios) y fuentes oficiales.</p>
{pie()}</section>"""


def pagina_resumen(d):
    p = d.get("pedido", {})
    ficha = [("Empresa", d.get("empresa")), ("Presupuesto", f'n.º {d.get("numero","—")} · {d.get("fecha_presupuesto","—")}'),
             ("Validez", d.get("validez")), ("Obra", d.get("obra")), ("Lugar", d.get("lugar")),
             ("Suma de partidas", euros(p.get("suma_partidas"), 2)), ("Recargos", euros(p.get("recargos"), 2) if p.get("recargos") else None),
             ("Base imponible", euros(p.get("base"), 2)), ("IVA", f'{num(p.get("iva_pct"))} % · {euros(p.get("iva"), 2)}' if p.get("iva_pct") not in (None, "") else None),
             ("Total pedido", euros(p.get("total"), 2)), ("He supuesto", d.get("supuestos"))]
    filas = "".join(f"<tr><td style='width:30%;color:{SUAVE}'>{e(k)}</td><td><b>{e(v)}</b></td></tr>" for k, v in ficha if v not in (None, "", "—"))
    claves = "".join(f"<li>{e(x)}</li>" for x in d.get("claves", []))
    cuentas = f'<div class="aviso" style="margin-top:8px"><b>Las cuentas:</b> {e(d.get("cuentas"))}</div>' if d.get("cuentas") else ""
    return f"""<section class="pag">{cabecera(d,2)}
<h2>Resumen</h2>
<div class="gris"><ul>{claves}</ul></div>
<h3>Las 5 notas</h3>
{barras_notas(d.get("notas", []))}
<p style="font-size:10.5px;color:{SUAVE}">Nota final = media ponderada de las cinco. 75 o más: se puede firmar · 50-74: negocia antes · menos de 50: pide otro presupuesto.</p>
<h3>El presupuesto</h3>
<table>{filas}</table>
{cuentas}
{pie()}</section>"""


def pagina_precios(d):
    p, dc = d.get("pedido", {}), d.get("deberia_costar", {})
    partidas = d.get("partidas", [])
    filas = ""
    MAX = 14
    if len(partidas) > MAX:  # primero las que más se pasan; el resto, en el chat
        orden = sorted(range(len(partidas)), key=lambda i: -(numero(partidas[i].get("sobrecoste")) or 0))[:MAX]
        visibles = [partidas[i] for i in sorted(orden)]
    else:
        visibles = partidas
    for x in visibles:
        ref = f'{euros(x.get("ref_min"))} – {euros(x.get("ref_max"))}' if numero(x.get("ref_max")) else "sin referencia"
        filas += (f"<tr><td>{e(x.get('cod'))}</td><td>{e(corta(x.get('partida'), 40))}</td><td class='n'>{euros(x.get('pedido'))}/{e(x.get('ud',''))}</td>"
                  f"<td class='n'>{ref}</td><td class='n'>{mini_barra(x.get('diferencia_pct'))}</td>"
                  f"<td>{chip(corta(x.get('veredicto') or '—', 14), color_veredicto(x.get('veredicto')))}</td><td>{e(corta(x.get('fuente'), 16))}</td></tr>")
    if len(partidas) > MAX:
        filas += f"<tr><td></td><td colspan='6' style='color:{SUAVE}'>Las {MAX} partidas que más se pasan; las otras {len(partidas)-MAX}, en el chat.</td></tr>"
    sobra = "".join(f"<li>{e(x.get('que'))}{(' · <b>' + euros(x.get('cifra')) + '</b>') if x.get('cifra') not in (None, '') else ''}</li>" for x in d.get("sobra", [])[:5])
    return f"""<section class="pag">{cabecera(d,3)}
<h2>Los precios, partida a partida</h2>
<p>{e(d.get("precios_lectura",""))}</p>
{barra_pedido(p.get("total"), dc)}
<div class="caja-roja" style="margin:6px 0 4px"><b style="color:{ACENTO}">Lo que sobra o está caro</b><ul>{sobra}</ul></div>
<h3>Cada partida frente a su referencia</h3>
<table class="tp" style="table-layout:fixed"><colgroup><col style="width:7%"><col style="width:31%"><col style="width:12%"><col style="width:15%"><col style="width:13%"><col style="width:11%"><col style="width:11%"></colgroup>
<tr><th>Cód.</th><th>Partida</th><th class='n'>Piden</th><th class='n'>Referencia</th><th class='n'>Diferencia</th><th>Veredicto</th><th>Fuente</th></tr>{filas}</table>
{pie()}</section>"""


def pagina_falta_iva(d):
    faltas = d.get("faltas", [])
    ff = "".join(f"<tr><td><b>{e(f.get('que'))}</b></td><td>{e(corta(f.get('por_que'), 110))}</td><td class='n'>{euros(f.get('min'))} – {euros(f.get('max'))}</td></tr>" for f in faltas[:10])
    fmin = sum(numero(f.get("min")) or 0 for f in faltas)
    fmax = sum(numero(f.get("max")) or 0 for f in faltas)
    if faltas:
        ff += f"<tr><td colspan='2'><b>Lo que puede sumar</b></td><td class='n'><b>{euros(fmin)} – {euros(fmax)}</b></td></tr>"
    iv = d.get("iva", {})
    cond = "".join(f"<tr><td>{e(c.get('condicion'))}</td><td>{chip(c.get('cumple') or '—', color_estado(c.get('cumple')))}</td><td>{e(corta(c.get('detalle'), 90))}</td></tr>" for c in iv.get("condiciones", [])[:6])
    papeles = "".join(f"<li>{e(x)}</li>" for x in d.get("papeles", [])[:6])
    dif = iv.get("diferencia")
    caja_iva = (f'<div class="fila" style="margin-bottom:8px"><div class="dato"><small>IVA que aplican</small><b>{num(iv.get("aplicado"))} %</b></div>'
                f'<div class="dato"><small>IVA que puede tocar</small><b>{e(iv.get("que_toca","—"))}</b></div>'
                f'<div class="dato"><small>Diferencia</small><b style="color:{ACENTO}">{euros(dif) if dif not in (None, "") else "—"}</b></div></div>')
    efectivo = f'<div class="aviso" style="margin-top:6px"><b>Pago en efectivo:</b> {e(iv.get("efectivo"))}</div>' if iv.get("efectivo") else ""
    return f"""<section class="pag">{cabecera(d,4)}
<h2>Lo que falta</h2>
<table><tr><th style="width:28%">Qué falta</th><th>Por qué hace falta</th><th class='n'>Puede costar</th></tr>{ff}</table>
<h2 style="margin-top:16px">El IVA y los papeles</h2>
{caja_iva}
<p>{e(iv.get("por_que",""))}</p>
<table><tr><th style="width:36%">Condición para el 10 %</th><th>¿Se cumple?</th><th>Detalle</th></tr>{cond}</table>
{efectivo}
<h3>Papeles</h3>
<ul>{papeles}</ul>
{pie()}</section>"""


def pagina_condiciones(d):
    cs = d.get("condiciones", [])
    filas = "".join(f"<tr><td><b>{e(c.get('tema'))}</b><br>{chip(c.get('estado') or '—', color_estado(c.get('estado')))}</td>"
                    f"<td>{e(corta(c.get('dice'), 90))}</td><td>{e(corta(c.get('problema'), 110))}</td><td>{e(corta(c.get('pedir'), 100))}</td></tr>" for c in cs[:9])
    em = d.get("empresa_info", {})
    comp = "".join(f"<tr><td><b>{e(x.get('que'))}</b></td><td>{e(corta(x.get('como'), 120))}</td></tr>" for x in em.get("comprobar", [])[:6])
    return f"""<section class="pag">{cabecera(d,5)}
<h2>Las condiciones</h2>
<table><tr><th style="width:18%">Tema</th><th style="width:25%">Qué dice</th><th>El problema</th><th style="width:27%">Qué pedir por escrito</th></tr>{filas}</table>
<h2 style="margin-top:16px">La empresa</h2>
<div class="gris"><p style="margin:0">{e(em.get("encontrado",""))}</p></div>
<h3>Antes de firmar, comprueba</h3>
<table>{comp}</table>
{pie()}</section>"""


def pagina_final(d):
    neg = "".join(f"<tr><td>{i+1}</td><td>{e(x.get('que'))}</td><td class='n'><b>{euros(x.get('ahorro')) if x.get('ahorro') not in (None, '', 0) else '—'}</b></td></tr>" for i, x in enumerate(d.get("negociar", [])[:7]))
    total_ahorro = sum(numero(x.get("ahorro")) or 0 for x in d.get("negociar", [])[:7])
    if total_ahorro:
        neg += f"<tr><td></td><td><b>Lo que puedes ahorrar negociando</b></td><td class='n'><b style='color:{ACENTO}'>{euros(total_ahorro)}</b></td></tr>"
    preg = "".join(f"<li>{e(x)}</li>" for x in d.get("preguntas", [])[:10])

    def dominio(u):
        return u.split("//")[-1].split("/")[0].replace("www.", "") if u else ""
    fuentes = "".join(f"<li>{e(corta(x.get('nombre'), 70))}{(' · <a href=\"'+e(x['enlace'])+'\">'+e(dominio(x['enlace']))+'</a>') if x.get('enlace') else ''}</li>" for x in d.get("fuentes", [])[:14])
    return f"""<section class="pag">{cabecera(d,6)}
<h2>Qué negociar</h2>
<table><tr><th style="width:5%">#</th><th>Qué pedir</th><th class='n'>Ahorro</th></tr>{neg}</table>
<h3>Las preguntas para el albañil</h3>
<ol style="margin-top:0">{preg}</ol>
<h3>Fuentes</h3>
<ul style="font-size:8.8px;line-height:1.35;columns:2;column-gap:18px;margin-bottom:0">{fuentes}</ul>
<div class="aviso" style="margin-top:8px">Revisión orientativa hecha con IA a partir del presupuesto y de precios de referencia públicos. Los precios cambian según la zona, la calidad
y el acceso a la obra. No sustituye a un aparejador, un arquitecto técnico ni un abogado: comprueba los datos antes de firmar.</div>
{pie()}</section>"""


def construir_html(d):
    paginas = [pagina_portada(d), pagina_resumen(d), pagina_precios(d), pagina_falta_iva(d), pagina_condiciones(d), pagina_final(d)]
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Revisión de presupuesto · {e(d.get("empresa"))}</title>'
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
    pdf = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).with_name("informe-presupuesto.pdf")
    html_path = pdf.with_suffix(".html")
    html_path.write_text(construir_html(datos), encoding="utf-8")
    ok, info = a_pdf(str(html_path), str(pdf))
    if ok:
        print(f"PDF: {pdf}\nHTML: {html_path}")
    else:
        print(f"HTML: {html_path}\nNo he podido crear el PDF ({info}). Abre el HTML en el navegador y usa Imprimir → Guardar como PDF.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Informe de valoración de una vivienda (España): datos.json → HTML → PDF de 6 páginas.

Solo usa la biblioteca estándar de Python. Para el PDF busca Chrome, Edge, Brave o
Chromium y les pide que impriman el HTML. Si no encuentra ninguno, deja el HTML:
se abre en el navegador y Imprimir → Guardar como PDF.

Uso:
  python3 informe.py datos.json                 # crea informe-valoracion.html y .pdf al lado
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
TINTA, SUAVE, LINEA, FONDO, ACENTO = "#13253b", "#5b6b7e", "#dfe5ec", "#f5f7fa", "#c8553d"


def e(x):
    return html.escape("" if x is None else str(x))


def euros(n, dec=0):
    if n is None or n == "":
        return "—"
    try:
        n = float(n)
    except (TypeError, ValueError):
        return e(n)
    s = f"{n:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def num(n, dec=0):
    if n is None or n == "":
        return "—"
    try:
        n = float(n)
    except (TypeError, ValueError):
        return e(n)
    return f"{n:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(n, dec=1):
    return "—" if n in (None, "") else f"{num(n, dec)} %"


def color(nota):
    try:
        nota = float(nota)
    except (TypeError, ValueError):
        return SUAVE
    return VERDE if nota >= 70 else AMBAR if nota >= 40 else ROJO


# ---------- gráficos SVG ----------

def medidor(nota, tam=260):
    nota = max(0, min(100, float(nota or 0)))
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
        n = max(0, min(100, float(it.get("nota", 0) or 0)))
        w = (ancho - 250) * n / 100
        filas += (f'<text x="0" y="{y+20}" font-size="14" font-weight="600" fill="{TINTA}">{e(it.get("nombre"))}</text>'
                  f'<text x="0" y="{y+37}" font-size="11" fill="{SUAVE}">Pesa un {e(it.get("peso"))} %</text>'
                  f'<rect x="200" y="{y+10}" width="{ancho-250}" height="18" rx="9" fill="{LINEA}"/>'
                  f'<rect x="200" y="{y+10}" width="{w:.1f}" height="18" rx="9" fill="{color(n)}"/>'
                  f'<text x="{ancho-4}" y="{y+25}" text-anchor="end" font-size="15" font-weight="800" fill="{color(n)}">{n:.0f}</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(items)}" width="100%">{filas}</svg>'


def barras_m2(filas_datos, este, referencias, ancho=640):
    """Barras horizontales de €/m²: comparables, este piso y referencias de la zona."""
    datos = [(c.get("titulo") or c.get("calle") or "Comparable", float(c.get("eur_m2") or 0), "comp") for c in filas_datos if c.get("eur_m2")]
    datos += [(r.get("nombre"), float(r.get("eur_m2") or 0), "ref") for r in referencias
              if r.get("eur_m2") and "este piso" not in (r.get("nombre") or "").lower()]
    if este:
        datos.append(("ESTE PISO (precio pedido)", float(este), "este"))
    datos.sort(key=lambda d: d[1])
    if not datos:
        return ""
    tope = max(d[1] for d in datos) * 1.12
    alto, izq = 27, 255
    svg = ""
    for i, (nombre, v, tipo) in enumerate(datos):
        y = i * alto
        w = (ancho - izq - 70) * v / tope
        col = ACENTO if tipo == "este" else ("#7b8fa6" if tipo == "ref" else "#2f5d8a")
        peso = "800" if tipo != "comp" else "500"
        corto = nombre if len(nombre) <= 38 else nombre[:36] + "…"
        svg += (f'<text x="{izq-8}" y="{y+17}" text-anchor="end" font-size="11.5" font-weight="{peso}" fill="{TINTA}">{e(corto)}</text>'
                f'<rect x="{izq}" y="{y+5}" width="{w:.1f}" height="16" rx="4" fill="{col}"/>'
                f'<text x="{izq+w+6:.1f}" y="{y+18}" font-size="11.5" font-weight="{peso}" fill="{TINTA}">{num(v)} €/m²</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(datos)+4}" width="100%">{svg}</svg>'


def rango_valor(valor, pedido, ancho=640):
    try:
        vmin, vmed, vmax = float(valor["min"]), float(valor["medio"]), float(valor["max"])
    except (KeyError, TypeError, ValueError):
        return ""
    p = float(pedido) if pedido else None
    lo = min(vmin, p or vmin) * 0.93
    hi = max(vmax, p or vmax) * 1.05
    x = lambda v: 20 + (ancho - 40) * (v - lo) / (hi - lo)
    svg = (f'<rect x="20" y="44" width="{ancho-40}" height="12" rx="6" fill="{LINEA}"/>'
           f'<rect x="{x(vmin):.1f}" y="40" width="{x(vmax)-x(vmin):.1f}" height="20" rx="10" fill="{VERDE}" opacity="0.85"/>'
           f'<line x1="{x(vmed):.1f}" y1="32" x2="{x(vmed):.1f}" y2="68" stroke="{TINTA}" stroke-width="3"/>'
           f'<text x="{x(vmed):.1f}" y="24" text-anchor="middle" font-size="13" font-weight="800" fill="{TINTA}">Valor estimado {euros(vmed)}</text>'
           f'<text x="{x(vmin):.1f}" y="84" text-anchor="middle" font-size="11" fill="{SUAVE}">{euros(vmin)}</text>'
           f'<text x="{x(vmax):.1f}" y="84" text-anchor="middle" font-size="11" fill="{SUAVE}">{euros(vmax)}</text>')
    if p:
        svg += (f'<polygon points="{x(p)-8:.1f},100 {x(p)+8:.1f},100 {x(p):.1f},88" fill="{ACENTO}"/>'
                f'<text x="{x(p):.1f}" y="116" text-anchor="middle" font-size="12" font-weight="800" fill="{ACENTO}">Precio pedido {euros(p)}</text>')
    return f'<svg viewBox="0 0 {ancho} 122" width="100%">{svg}</svg>'


def linea(serie, ancho=640, alto=200):
    puntos = [(s.get("periodo"), float(s.get("eur_m2"))) for s in serie if s.get("eur_m2") not in (None, "")]
    if len(puntos) < 2:
        return ""
    vals = [v for _, v in puntos]
    lo, hi = min(vals) * 0.97, max(vals) * 1.03
    izq, abajo = 50, 30
    X = lambda i: izq + (ancho - izq - 20) * i / (len(puntos) - 1)
    Y = lambda v: 10 + (alto - abajo - 10) * (1 - (v - lo) / (hi - lo))
    d = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, (_, v) in enumerate(puntos))
    area = d + f" L{X(len(puntos)-1):.1f},{alto-abajo} L{X(0):.1f},{alto-abajo} Z"
    svg = f'<path d="{area}" fill="#2f5d8a" opacity="0.10"/><path d="{d}" fill="none" stroke="#2f5d8a" stroke-width="3"/>'
    for i, (p, v) in enumerate(puntos):
        svg += f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4" fill="#2f5d8a"/>'
        if i in (0, len(puntos) - 1) or len(puntos) <= 7:
            svg += f'<text x="{X(i):.1f}" y="{alto-10}" text-anchor="middle" font-size="10.5" fill="{SUAVE}">{e(str(p).split("(")[0].strip()[:14])}</text>'
        if i in (0, len(puntos) - 1):
            svg += f'<text x="{X(i):.1f}" y="{Y(v)-10:.1f}" text-anchor="middle" font-size="12" font-weight="800" fill="{TINTA}">{num(v)}</text>'
    return f'<svg viewBox="0 0 {ancho} {alto}" width="100%">{svg}</svg>'


def barras_barrio(puntos, ancho=640):
    alto, svg = 34, ""
    for i, p in enumerate(puntos):
        y = i * alto
        n = max(0, min(10, float(p.get("nota", 0) or 0)))
        w = (ancho - 230) * n / 10
        svg += (f'<text x="0" y="{y+19}" font-size="13" font-weight="600" fill="{TINTA}">{e(p.get("nombre"))}</text>'
                f'<rect x="150" y="{y+7}" width="{ancho-230}" height="16" rx="8" fill="{LINEA}"/>'
                f'<rect x="150" y="{y+7}" width="{w:.1f}" height="16" rx="8" fill="{color(n*10)}"/>'
                f'<text x="{ancho-4}" y="{y+20}" text-anchor="end" font-size="13" font-weight="800" fill="{color(n*10)}">{num(n,1)}/10</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(puntos)}" width="100%">{svg}</svg>'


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
h3 {{ font-size: 13px; margin: 14px 0 6px; text-transform: uppercase; letter-spacing: .05em; color: {SUAVE}; }}
p, li {{ font-size: 12px; line-height: 1.5; }}
.portada {{ background: linear-gradient(160deg, {TINTA} 0%, #1d3a5c 62%, #2f5d8a 100%); color: #fff; }}
.portada .cab {{ border-color: rgba(255,255,255,.5); color: rgba(255,255,255,.75); }}
.portada .cab b {{ color: #fff; }}
.portada .dato {{ color: {TINTA}; }}
.portada .pie {{ color: rgba(255,255,255,.7); border-color: rgba(255,255,255,.25); }}
.tarjeta {{ background: #fff; color: {TINTA}; border-radius: 16px; padding: 18px 22px; }}
.gris {{ background: {FONDO}; border-radius: 12px; padding: 12px 16px; }}
.sello {{ display: inline-block; padding: 7px 16px; border-radius: 999px; font-weight: 800; font-size: 15px; color: #fff; letter-spacing: .04em; }}
.fila {{ display: flex; gap: 14px; }}
.fila > * {{ flex: 1; }}
.dato {{ background: {FONDO}; border-radius: 10px; padding: 9px 12px; }}
.dato small {{ display: block; font-size: 10px; color: {SUAVE}; text-transform: uppercase; letter-spacing: .04em; }}
.dato b {{ font-size: 17px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 11px; }}
th {{ background: {TINTA}; color: #fff; text-align: left; padding: 6px 7px; font-weight: 600; }}
td {{ padding: 5px 7px; border-bottom: 1px solid {LINEA}; vertical-align: top; }}
tr:nth-child(even) td {{ background: {FONDO}; }}
td.n, th.n {{ text-align: right; white-space: nowrap; }}
.aviso {{ font-size: 10px; color: {SUAVE}; border-left: 3px solid {ACENTO}; padding: 6px 10px; background: #fbf3f1; border-radius: 0 8px 8px 0; }}
.anuncio {{ border: 2px dashed #9fb0c3; border-radius: 12px; padding: 14px 18px; }}
.anuncio .t {{ font-size: 16px; font-weight: 800; margin-bottom: 6px; }}
.anuncio p {{ white-space: pre-wrap; font-size: 11.5px; }}
ul {{ margin: 4px 0 0; padding-left: 18px; }}
a {{ color: #2f5d8a; text-decoration: none; }}
"""


def cabecera(d, pagina, total=6):
    return (f'<div class="cab"><span><b>Valoración de vivienda</b> · {e(d.get("direccion_corta") or d.get("direccion"))}</span>'
            f'<span>{e(d.get("fecha"))} · {pagina}/{total}</span></div>')


def pie():
    return ('<div class="pie"><span>Estimación orientativa hecha con IA a partir de datos públicos. No es una tasación oficial '
            '(esa la firma una sociedad de tasación homologada por el Banco de España).</span><span>Hecho con Claude</span></div>')


def pagina_portada(d):
    nota = d.get("nota", 0)
    v = d.get("valor", {})
    f = d.get("ficha", {})
    sello = (f'<span class="sello" style="background:{color(nota)}">{e(d.get("veredicto",""))}</span>' if d.get("veredicto") else "")
    datos = "".join(f'<div class="dato"><small>{e(k)}</small><b>{v_}</b></div>' for k, v_ in [
        ("Precio pedido", euros(f.get("precio"))),
        ("Superficie", f'{num(f.get("m2"))} m²'),
        ("Precio por m²", f'{num(f.get("eur_m2") or (float(f["precio"])/float(f["m2"]) if f.get("precio") and f.get("m2") else None))} €/m²'),
        ("Habitaciones · baños", f'{e(f.get("habitaciones","—"))} · {e(f.get("banos","—"))}'),
    ])
    return f"""<section class="pag portada">{cabecera(d,1)}
<div style="margin-top:26mm">
  <div style="font-size:13px;letter-spacing:.12em;text-transform:uppercase;opacity:.8">Informe de valoración</div>
  <h1 style="font-size:38px;margin-top:8px">{e(d.get("direccion"))}</h1>
  <div style="font-size:16px;opacity:.85">{e(d.get("zona",""))}</div>
</div>
<div class="tarjeta" style="margin-top:18mm;display:flex;gap:22px;align-items:center">
  <div style="text-align:center">{medidor(nota)}<div style="font-size:12px;color:{SUAVE};margin-top:-6px">Nota de la vivienda</div></div>
  <div style="flex:1">
    {sello}
    <p style="font-size:15px;line-height:1.45;margin:12px 0 10px"><b>{e(d.get("frase",""))}</b></p>
    <div style="font-size:12px;color:{SUAVE}">Valor estimado</div>
    <div style="font-size:26px;font-weight:800">{euros(v.get("min"))} – {euros(v.get("max"))}</div>
    <div style="font-size:12px;color:{SUAVE}">Punto medio {euros(v.get("medio"))} · {num(v.get("eur_m2"))} €/m²</div>
  </div>
</div>
<div class="fila" style="margin-top:8mm">{datos}</div>
<p style="margin-top:9mm;font-size:12px;opacity:.85">5 análisis hechos a la vez por 5 agentes de Claude: precio frente a la zona, barrio, números
(compra, hipoteca y alquiler), mercado, y el piso y su anuncio. Con datos de portales inmobiliarios, el Catastro y fuentes oficiales.</p>
{pie()}</section>"""


def pagina_resumen(d):
    f, c = d.get("ficha", {}), d.get("catastro", {})
    ficha = [("Dirección", d.get("direccion")), ("Zona", d.get("zona")), ("Precio pedido", euros(f.get("precio"))),
             ("Superficie (anuncio)", f'{num(f.get("m2"))} m² construidos'),
             ("Superficie (Catastro)", c.get("m2_texto")), ("Año de construcción", c.get("anio") or f.get("anio")),
             ("Habitaciones · baños", f'{e(f.get("habitaciones","—"))} · {e(f.get("banos","—"))}'),
             ("Planta", f.get("planta")), ("Estado", f.get("estado")), ("Comunidad", euros(f.get("comunidad_mes")) + " al mes" if f.get("comunidad_mes") else None),
             ("Otros", f.get("extras")), ("Anuncio", f.get("enlace"))]
    filas = "".join(f"<tr><td style='width:34%;color:{SUAVE}'>{e(k)}</td><td><b>{e(v)}</b></td></tr>" for k, v in ficha if v not in (None, "", "— m² construidos"))
    claves = "".join(f"<li>{e(x)}</li>" for x in d.get("claves", []))
    cat = f'<div class="aviso" style="margin-top:8px">{e(c.get("nota"))}</div>' if c.get("nota") else ""
    return f"""<section class="pag">{cabecera(d,2)}
<h2>Resumen</h2>
<div class="gris"><ul>{claves}</ul></div>
<h3>Las 5 notas</h3>
{barras_notas(d.get("notas", []))}
<p style="font-size:11px;color:{SUAVE}">Nota final = media ponderada de las cinco. 70 o más: buena compra al precio pedido · 40-69: negociable · menos de 40: cara o con problemas.</p>
<h3>Ficha</h3>
<table>{filas}</table>
{cat}
{pie()}</section>"""


def pagina_comparables(d):
    comps = d.get("comparables", [])
    f = d.get("ficha", {})
    este = f.get("eur_m2") or (float(f["precio"]) / float(f["m2"]) if f.get("precio") and f.get("m2") else None)
    filas = "".join(
        f"<tr><td>{i+1}</td><td>{e(c.get('titulo'))}</td><td class='n'>{euros(c.get('precio'))}</td><td class='n'>{num(c.get('m2'))}</td>"
        f"<td class='n'><b>{num(c.get('eur_m2'))}</b></td><td>{e(c.get('hab',''))}</td><td>{e(c.get('planta',''))}</td><td>{e(c.get('fuente',''))}</td></tr>"
        for i, c in enumerate(comps))
    return f"""<section class="pag">{cabecera(d,3)}
<h2>Precio frente a la zona</h2>
<p>{e(d.get("comparables_lectura",""))}</p>
{rango_valor(d.get("valor", {}), f.get("precio"))}
<h3>Pisos parecidos en venta y precios de referencia (€/m²)</h3>
{barras_m2(comps, este, d.get("referencias_m2", []))}
<h3>Comparables</h3>
<table><tr><th>#</th><th>Piso</th><th class='n'>Precio</th><th class='n'>m²</th><th class='n'>€/m²</th><th>Hab.</th><th>Planta</th><th>Fuente</th></tr>{filas}</table>
{pie()}</section>"""


def pagina_barrio_mercado(d):
    b, m = d.get("barrio", {}), d.get("mercado", {})
    fuertes = "".join(f"<li>{e(x)}</li>" for x in b.get("fuertes", []))
    flojos = "".join(f"<li>{e(x)}</li>" for x in b.get("flojos", []))
    detalle = "".join(f"<tr><td style='width:24%'><b>{e(p.get('nombre'))}</b></td><td>{e(p.get('detalle',''))}</td></tr>" for p in b.get("puntos", []))
    tv = m.get("tiempo_venta_dias")
    return f"""<section class="pag">{cabecera(d,4)}
<h2>Barrio</h2>
{barras_barrio(b.get("puntos", []))}
<table style="margin-top:6px">{detalle}</table>
<div class="fila" style="margin-top:10px"><div class="gris"><b style="color:{VERDE}">A favor</b><ul>{fuertes}</ul></div>
<div class="gris"><b style="color:{ROJO}">En contra</b><ul>{flojos}</ul></div></div>
<h2 style="margin-top:16px">Mercado</h2>
<div class="fila">
  <div style="flex:2"><h3 style="margin-top:0">Precio medio de venta (€/m²)</h3>{linea(m.get("evolucion", []))}<div style="font-size:9.5px;color:{SUAVE}">{e(m.get("serie_fuente",""))}</div></div>
  <div class="dato" style="flex:1;align-self:center;text-align:center"><small>Tiempo medio para venderse</small>
    <b style="font-size:30px">{e(tv) if tv not in (None, "") else "—"}</b><div style="font-size:11px">días · {e(m.get("tiempo_venta_fuente",""))}</div></div>
</div>
<p>{e(m.get("lectura",""))}</p>
{pie()}</section>"""


def pagina_numeros(d):
    n = d.get("numeros", {})
    precio = float(d.get("ficha", {}).get("precio") or 0)
    compra = [x for x in n.get("compra", []) if not str(x.get("concepto", "")).lower().startswith(("total", "precio"))]
    gastos = sum(float(x.get("importe") or 0) for x in compra)
    fc = f"<tr><td>Precio pedido</td><td class='n'>{euros(precio)}</td></tr>" if precio else ""
    fc += "".join(f"<tr><td>{e(x.get('concepto'))}</td><td class='n'>{euros(x.get('importe'))}</td></tr>" for x in compra)
    if compra:
        fc += f"<tr><td><b>Gastos de compra</b></td><td class='n'><b>{euros(gastos)}</b></td></tr>"
        fc += f"<tr><td><b>Total para comprarlo</b></td><td class='n'><b>{euros(precio + gastos)}</b></td></tr>"
    h = n.get("hipoteca", {})
    alq = [("Alquiler estimado", euros(n.get("alquiler_mes")) + " al mes" if n.get("alquiler_mes") else "—"),
           ("Rentabilidad bruta", pct(n.get("rentabilidad_bruta"))), ("Rentabilidad neta", pct(n.get("rentabilidad_neta"))),
           ("Años para recuperar la compra con el alquiler", num(n.get("anios_recuperar"), 1))]
    fa = "".join(f"<tr><td>{e(k)}</td><td class='n'><b>{v}</b></td></tr>" for k, v in alq)
    return f"""<section class="pag">{cabecera(d,5)}
<h2>Los números</h2>
<h3>Lo que cuesta comprarlo</h3>
<table><tr><th>Concepto</th><th class='n'>Importe</th></tr>{fc}</table>
<h3>Hipoteca</h3>
<div class="fila">
 <div class="dato"><small>Préstamo</small><b>{euros(h.get("importe"))}</b></div>
 <div class="dato"><small>Plazo · tipo</small><b>{e(h.get("anios","—"))} años · {e(str(h.get("tipo","—")).split("(")[0].strip())}</b></div>
 <div class="dato"><small>Cuota al mes</small><b style="color:{ACENTO}">{euros(h.get("cuota"))}</b></div>
 <div class="dato"><small>Ahorro que necesitas</small><b>{euros(h.get("ahorro_necesario"))}</b></div>
</div>
<p style="font-size:11px;color:{SUAVE}">{e(h.get("nota",""))}</p>
<h3>Si lo alquilas</h3>
<table><tr><th>Dato</th><th class='n'>Valor</th></tr>{fa}</table>
<p>{e(n.get("lectura",""))}</p>
{pie()}</section>"""


def pagina_final(d):
    a = d.get("anuncio", {})
    riesgos = "".join(f"<tr><td><b>{e(r.get('riesgo'))}</b></td><td>{e(r.get('que_hacer'))}</td></tr>" for r in d.get("riesgos", []))
    pasos = "".join(f"<li>{e(x)}</li>" for x in d.get("pasos", []))
    def dominio(u):
        return u.split("//")[-1].split("/")[0].replace("www.", "") if u else ""
    fuentes = "".join(f"<li>{e(x.get('nombre'))}{(' · <a href=\"'+e(x['enlace'])+'\">'+e(dominio(x['enlace']))+'</a>') if x.get('enlace') else ''}</li>" for x in d.get("fuentes", [])[:12])
    oferta = d.get("oferta", {})
    cajas = [(k, oferta.get(c)) for k, c in (("Oferta para abrir", "abrir"), ("Hasta donde subiría", "tope"), ("Precio para ponerlo a la venta", "venta"))
             if oferta.get(c) not in (None, "", 0, "0")]
    of = ('<div class="fila" style="margin-bottom:8px">' + "".join(f'<div class="dato"><small>{k}</small><b>{euros(v)}</b></div>' for k, v in cajas) + "</div>") if cajas else ""
    return f"""<section class="pag">{cabecera(d,6)}
<h2>Qué hacer</h2>
{of}
<ol style="margin-top:0">{pasos}</ol>
<h3>Riesgos y cómo cubrirte</h3>
<table><tr><th style="width:38%">Riesgo</th><th>Qué hacer</th></tr>{riesgos}</table>
<h3>El anuncio, listo para subir al portal</h3>
<div class="anuncio"><div class="t">{e(a.get("titulo"))}</div><p>{e(a.get("texto"))}</p></div>
<h3>Fuentes</h3>
<ul style="font-size:9px;line-height:1.35;columns:2;column-gap:18px;margin-bottom:0">{fuentes}</ul>
<div class="aviso" style="margin-top:8px">Estimación orientativa hecha con IA a partir de anuncios y datos públicos. No es una tasación oficial:
la que vale para una hipoteca la firma una sociedad de tasación homologada por el Banco de España (Orden ECO/805/2003). Comprueba los datos antes de decidir.</div>
{pie()}</section>"""


def construir_html(d):
    paginas = [pagina_portada(d), pagina_resumen(d), pagina_comparables(d), pagina_barrio_mercado(d), pagina_numeros(d), pagina_final(d)]
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Valoración · {e(d.get("direccion"))}</title>'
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
    pdf = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).with_name("informe-valoracion.pdf")
    html_path = pdf.with_suffix(".html")
    html_path.write_text(construir_html(datos), encoding="utf-8")
    ok, info = a_pdf(str(html_path), str(pdf))
    if ok:
        print(f"PDF: {pdf}\nHTML: {html_path}")
    else:
        print(f"HTML: {html_path}\nNo he podido crear el PDF ({info}). Abre el HTML en el navegador y usa Imprimir → Guardar como PDF.")


if __name__ == "__main__":
    main()

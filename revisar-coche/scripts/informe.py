#!/usr/bin/env python3
"""Informe de revisión de un coche de segunda mano (España): datos.json → HTML → PDF de 6 páginas.

Solo usa la biblioteca estándar de Python. Para el PDF busca Chrome, Edge, Brave o
Chromium y les pide que impriman el HTML. Si no encuentra ninguno, deja el HTML:
se abre en el navegador y Imprimir → Guardar como PDF.

Uso:
  python3 informe.py datos.json                 # crea informe-coche.html y .pdf al lado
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
        w = (ancho - 290) * n / 100
        filas += (f'<text x="0" y="{y+20}" font-size="14" font-weight="600" fill="{TINTA}">{e(it.get("nombre"))}</text>'
                  f'<text x="0" y="{y+37}" font-size="11" fill="{SUAVE}">Pesa un {e(it.get("peso"))} %</text>'
                  f'<rect x="240" y="{y+10}" width="{ancho-290}" height="18" rx="9" fill="{LINEA}"/>'
                  f'<rect x="240" y="{y+10}" width="{w:.1f}" height="18" rx="9" fill="{color(n)}"/>'
                  f'<text x="{ancho-4}" y="{y+25}" text-anchor="end" font-size="15" font-weight="800" fill="{color(n)}">{n:.0f}</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(items)}" width="100%">{filas}</svg>'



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




def barras_precios(comps, pedido, valor, ancho=640):
    """Barras horizontales de precio: comparables y este coche."""
    datos = [((c.get("titulo") or "Comparable") + (f' · {c.get("anio")}' if c.get("anio") else ""), float(c.get("precio") or 0), "comp", c.get("km"))
             for c in comps if c.get("precio")]
    if pedido:
        datos.append(("ESTE COCHE (precio pedido)", float(pedido), "este", None))
    datos.sort(key=lambda d: d[1])
    if not datos:
        return ""
    tope = max(d[1] for d in datos) * 1.12
    alto, izq = 27, 270
    svg = ""
    for i, (nombre, v, tipo, km) in enumerate(datos):
        y = i * alto
        w = (ancho - izq - 120) * v / tope
        col = ACENTO if tipo == "este" else "#2f5d8a"
        peso = "800" if tipo == "este" else "500"
        corto = nombre if len(nombre) <= 40 else nombre[:38] + "…"
        extra = f" · {num(km)} km" if km else ""
        svg += (f'<text x="{izq-8}" y="{y+17}" text-anchor="end" font-size="11" font-weight="{peso}" fill="{TINTA}">{e(corto)}</text>'
                f'<rect x="{izq}" y="{y+5}" width="{w:.1f}" height="16" rx="4" fill="{col}"/>'
                f'<text x="{izq+w+6:.1f}" y="{y+18}" font-size="11" font-weight="{peso}" fill="{TINTA}">{euros(v)}{extra}</text>')
    return f'<svg viewBox="0 0 {ancho} {alto*len(datos)+4}" width="100%">{svg}</svg>'


CSS_EXTRA = f"""
.chip {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:10px; font-weight:700; color:#fff; }}
.mini td {{ font-size:10.5px; }}
.comp p, .comp li {{ font-size: 10.4px; line-height: 1.36; }}
.comp td {{ font-size: 9.8px; padding: 3.5px 6px; }}
.comp h3 {{ margin: 9px 0 4px; }}
.comp h2 {{ margin-bottom: 7px; }}
.comp .lp {{ font-size: 10px; padding: 4px 9px; margin: 3px 0; }}
.lp {{ border-left: 3px solid {AMBAR}; background:#fdf6e3; padding:6px 10px; border-radius:0 8px 8px 0; margin:5px 0; font-size:11px; }}
"""


def cabecera(d, pagina, total=6):
    return (f'<div class="cab"><span><b>Revisión de coche de segunda mano</b> · {e(d.get("coche_corto") or d.get("coche"))}</span>'
            f'<span>{e(d.get("fecha"))} · {pagina}/{total}</span></div>')


def pie():
    return ('<div class="pie"><span>Revisión orientativa hecha con IA a partir del anuncio y de datos públicos. Nadie ha visto el coche: '
            'no sustituye a la prueba ni a la revisión de un mecánico.</span><span>Hecho con Claude</span></div>')


def lista(xs):
    return "".join(f"<li>{e(x)}</li>" for x in xs if x)


def pagina_portada(d):
    nota = d.get("nota", 0)
    v, f, o = d.get("valor", {}), d.get("ficha", {}), d.get("oferta", {})
    sello = (f'<span class="sello" style="background:{color(nota)}">{e(d.get("veredicto",""))}</span>' if d.get("veredicto") else "")
    datos = "".join(f'<div class="dato"><small>{e(k)}</small><b>{v_}</b></div>' for k, v_ in [
        ("Precio pedido", euros(f.get("precio"))),
        ("Kilómetros", f'{num(f.get("km"))} km' if f.get("km") else "—"),
        ("Año", e(f.get("anio") or "—")),
        ("Etiqueta DGT", e(f.get("etiqueta") or "—")),
    ])
    oferta = ""
    if o.get("abrir") or o.get("tope"):
        oferta = (f'<div class="fila" style="margin-top:6mm"><div class="dato" style="background:#fff"><small>Oferta para abrir</small><b>{euros(o.get("abrir"))}</b></div>'
                  f'<div class="dato" style="background:#fff"><small>No pases de</small><b>{euros(o.get("tope"))}</b></div></div>')
    return f"""<section class="pag portada">{cabecera(d,1)}
<div style="margin-top:22mm">
  <div style="font-size:13px;letter-spacing:.12em;text-transform:uppercase;opacity:.8">Revisión antes de comprar</div>
  <h1 style="font-size:36px;margin-top:8px">{e(d.get("coche"))}</h1>
  <div style="font-size:16px;opacity:.85">{e(d.get("detalle",""))}</div>
</div>
<div class="tarjeta" style="margin-top:15mm;display:flex;gap:22px;align-items:center">
  <div style="text-align:center">{medidor(nota)}<div style="font-size:12px;color:{SUAVE};margin-top:-6px">Nota del coche</div></div>
  <div style="flex:1">
    {sello}
    <p style="font-size:15px;line-height:1.45;margin:12px 0 10px"><b>{e(d.get("frase",""))}</b></p>
    <div style="font-size:12px;color:{SUAVE}">Cuánto vale</div>
    <div style="font-size:26px;font-weight:800">{euros(v.get("min"))} – {euros(v.get("max"))}</div>
    <div style="font-size:12px;color:{SUAVE}">Punto medio {euros(v.get("medio"))}</div>
  </div>
</div>
{oferta}
<div class="fila" style="margin-top:6mm">{datos}</div>
<p style="margin-top:8mm;font-size:12px;opacity:.85">5 análisis hechos a la vez por 5 agentes de Claude: precio frente a coches parecidos, el modelo
(fallos conocidos y mantenimiento), papeles y garantía, lo que pagas de verdad, y el anuncio y su letra pequeña. Con portales españoles y fuentes oficiales.</p>
{pie()}</section>"""


def pagina_resumen(d):
    f = d.get("ficha", {})
    ficha = [("Coche", d.get("coche")), ("Precio pedido (contado)", euros(f.get("precio")) if f.get("precio") else None),
             ("Precio financiado", euros(f.get("precio_financiado")) if f.get("precio_financiado") else None),
             ("Kilómetros", f'{num(f.get("km"))} km' if f.get("km") else None), ("Año", f.get("anio")),
             ("Combustible · cambio", " · ".join(x for x in (f.get("combustible"), f.get("cambio")) if x) or None),
             ("Potencia", f.get("potencia")), ("Etiqueta DGT", f.get("etiqueta")), ("Garantía anunciada", f.get("garantia")),
             ("Vendedor", f.get("vendedor")), ("Provincia", f.get("provincia")), ("Otros", f.get("extras")), ("Anuncio", f.get("enlace"))]
    filas = "".join(f"<tr><td style='width:34%;color:{SUAVE}'>{e(k)}</td><td><b>{e(v)}</b></td></tr>" for k, v in ficha if v not in (None, ""))
    return f"""<section class="pag">{cabecera(d,2)}
<h2>Resumen</h2>
<div class="gris"><ul>{lista(d.get("claves", []))}</ul></div>
<h3>Las 5 notas</h3>
{barras_notas(d.get("notas", []))}
<p style="font-size:11px;color:{SUAVE}">Nota final = media ponderada de las cinco. 75 o más: compra · 55-74: negocia · 35-54: cuidado · menos de 35: no.</p>
<h3>Ficha</h3>
<table>{filas}</table>
{pie()}</section>"""


def pagina_precio(d):
    p, f = d.get("precio", {}), d.get("ficha", {})
    comps = p.get("comparables", [])
    filas = "".join(
        f"<tr><td>{i+1}</td><td>{e(c.get('titulo'))}</td><td>{e(c.get('anio',''))}</td><td class='n'>{num(c.get('km'))}</td>"
        f"<td class='n'><b>{euros(c.get('precio'))}</b></td><td>{e(c.get('vendedor',''))}</td><td>{e(c.get('fuente',''))}</td></tr>"
        for i, c in enumerate(comps))
    return f"""<section class="pag">{cabecera(d,3)}
<h2>Precio frente al mercado</h2>
<p>{e(p.get("lectura",""))}</p>
{rango_valor(d.get("valor", {}), f.get("precio"))}
<h3>Coches parecidos en venta</h3>
{barras_precios(comps, f.get("precio"), d.get("valor", {}))}
<h3>Comparables</h3>
<table class="mini"><tr><th>#</th><th>Coche</th><th>Año</th><th class='n'>Km</th><th class='n'>Precio</th><th>Vendedor</th><th>Portal</th></tr>{filas}</table>
{pie()}</section>"""


def pagina_modelo(d):
    m = d.get("modelo", {})
    fallos = "".join(f"<tr><td><b>{e(x.get('fallo'))}</b><br><span style='color:{SUAVE}'>{e(x.get('sintoma',''))}</span></td>"
                     f"<td>{e(x.get('cuando',''))}</td><td>{e(x.get('frecuencia',''))}</td><td class='n'>{e(x.get('coste',''))}</td></tr>"
                     for x in m.get("fallos", []))

    def chip(estado):
        s = (estado or "").lower()
        col = ROJO if "ya" in s else AMBAR if "pronto" in s else VERDE
        return f'<span class="chip" style="background:{col}">{e(estado)}</span>' if estado else ""
    mant = "".join(f"<tr><td><b>{e(x.get('que'))}</b></td><td>{e(x.get('cuando_km',''))}</td><td class='n'>{e(x.get('coste',''))}</td><td>{chip(x.get('estado'))}</td></tr>"
                   for x in m.get("mantenimiento", []))
    rec = lista(m.get("llamadas_revision", []))
    gp = m.get("gasto_proximo")
    return f"""<section class="pag">{cabecera(d,4)}
<h2>El modelo: lo que suele fallar y lo que toca</h2>
<p>{e(m.get("lectura",""))}</p>
<h3>Fallos conocidos de este motor y estos años</h3>
<table class="mini"><tr><th>Fallo y síntoma</th><th>Cuándo sale</th><th>Frecuencia</th><th class='n'>Coste aprox.</th></tr>{fallos}</table>
<h3>Mantenimiento según los km</h3>
<table class="mini"><tr><th>Qué</th><th>Cuándo</th><th class='n'>Coste aprox.</th><th>Estado</th></tr>{mant}</table>
{f'<div class="dato" style="margin-top:10px"><small>Gasto previsible en los próximos 30.000 km</small><b style="color:{ACENTO}">{euros(gp)}</b></div>' if gp else ''}
<h3>Llamadas a revisión</h3>
<ul>{rec or "<li>—</li>"}</ul>
{pie()}</section>"""


def pagina_papeles_pagas(d):
    p, g = d.get("papeles", {}), d.get("pagas", {})
    inf = p.get("informe_dgt", {}) or {}
    gar = p.get("garantia", {}) or {}
    filas_p = [("Etiqueta DGT", p.get("etiqueta")), ("Zonas de bajas emisiones", p.get("zbe")), ("ITV", p.get("itv")),
               ("Informe de la DGT", " · ".join(x for x in (inf.get("que_dice"), inf.get("donde"), inf.get("tasa")) if x)),
               ("Garantía anunciada", gar.get("anunciada")), ("Garantía por ley", gar.get("legal"))]
    tp = "".join(f"<tr><td style='width:28%'><b>{e(k)}</b></td><td>{e(v)}</td></tr>" for k, v in filas_p if v)
    costes = "".join(f"<tr><td>{e(x.get('concepto'))}<br><span style='color:{SUAVE};font-size:10px'>{e(x.get('nota',''))}</span></td><td class='n'><b>{euros(x.get('importe')) if isinstance(x.get('importe'), (int, float)) else e(x.get('importe'))}</b></td></tr>"
                     for x in g.get("costes", []))
    fin = g.get("financiacion") or {}
    bloque_fin = ""
    if fin.get("financiado_total"):
        bloque_fin = f"""<h3>Si lo financias como dice el anuncio</h3>
<div class="fila">
 <div class="dato"><small>Al contado</small><b>{euros(fin.get("contado"))}</b></div>
 <div class="dato"><small>Pagas en total financiando</small><b>{euros(fin.get("financiado_total"))}</b></div>
 <div class="dato"><small>De más</small><b style="color:{ACENTO}">{euros(fin.get("sobrecoste"))}</b></div>
 <div class="dato"><small>Plazo · TAE</small><b>{e(fin.get("meses","—"))} meses · {e(fin.get("tae","—"))}</b></div>
</div>
<p style="font-size:11px">{e(fin.get("lectura",""))}</p>"""
    if not bloque_fin and fin.get("tin_umbral"):
        bloque_fin = f"""<h3>El precio más bajo solo vale financiando</h3>
<div class="fila">
 <div class="dato"><small>Al contado</small><b>{euros(fin.get("contado"))}</b></div>
 <div class="dato"><small>Precio si financias</small><b>{euros(fin.get("precio_financiado"))}</b></div>
 <div class="dato"><small>Meses</small><b>{e(fin.get("meses","—"))}</b></div>
 <div class="dato"><small>Sale más caro con un interés de más del</small><b style="color:{ACENTO}">{e(fin.get("tin_umbral"))}</b></div>
</div>
<p style="font-size:11px">{e(fin.get("lectura",""))}</p>"""
    seg = g.get("seguro") or {}
    return f"""<section class="pag comp">{cabecera(d,5)}
<h2>Papeles y garantía</h2>
<table class="mini">{tp}</table>
{f'<div class="aviso" style="margin-top:6px">{e(gar.get("lectura"))}</div>' if gar.get("lectura") else ''}
<h3>Pide antes de pagar</h3>
<ul>{lista(p.get("pedir", [])[:6])}</ul>
<h2 style="margin-top:12px">Lo que pagas de verdad</h2>
<table class="mini"><tr><th>Concepto</th><th class='n'>Importe</th></tr>{costes}</table>
{f'<p style="font-size:11px;color:{SUAVE}">Seguro aproximado: {euros(seg.get("min"))} – {euros(seg.get("max"))} al año ({e(seg.get("fuente",""))}).</p>' if seg.get("min") else ''}
{bloque_fin}
<p style="font-size:11px">{e(g.get("lectura",""))}</p>
{pie()}</section>"""


def pagina_final(d):
    a = d.get("anuncio", {})
    o = d.get("oferta", {})

    def dominio(u):
        return u.split("//")[-1].split("/")[0].replace("www.", "") if u else ""
    fuentes = "".join(f"<li>{e(x.get('nombre'))}{(' · <a href=\"'+e(x['enlace'])+'\">'+e(dominio(x['enlace']))+'</a>') if x.get('enlace') else ''}</li>" for x in d.get("fuentes", [])[:10])
    lp = "".join(f'<div class="lp"><b>«{e(x.get("dice"))}»</b> → {e(x.get("significa"))}</div>' for x in a.get("letra_pequena", [])[:5])
    nc = lista(a.get("no_cuadra", [])[:4])
    return f"""<section class="pag comp">{cabecera(d,6)}
<h2>Qué hacer</h2>
<div class="fila" style="margin-bottom:8px">
 <div class="dato"><small>Oferta para abrir</small><b>{euros(o.get("abrir"))}</b></div>
 <div class="dato"><small>No pases de</small><b style="color:{ACENTO}">{euros(o.get("tope"))}</b></div>
 <div class="dato"><small>Cuánto vale</small><b>{euros(d.get("valor", {}).get("medio"))}</b></div>
</div>
<h3>La letra pequeña del anuncio</h3>
{lp}
{f'<ul style="margin-top:2px">{nc}</ul>' if nc else ''}
<div class="fila">
 <div><h3>Pregunta al vendedor</h3><ol style="margin:0;padding-left:16px">{lista(d.get("preguntas", [])[:7])}</ol></div>
 <div><h3>Mira en la prueba</h3><ol style="margin:0;padding-left:16px">{lista(d.get("prueba", [])[:7])}</ol></div>
</div>
<h3>Fuentes</h3>
<ul style="font-size:9px;line-height:1.35;columns:2;column-gap:18px;margin-bottom:0">{fuentes}</ul>
{pie()}</section>"""


def construir_html(d):
    paginas = [pagina_portada(d), pagina_resumen(d), pagina_precio(d), pagina_modelo(d), pagina_papeles_pagas(d), pagina_final(d)]
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Revisión · {e(d.get("coche"))}</title>'
            f"<style>{CSS}{CSS_EXTRA}</style></head><body>{''.join(paginas)}</body></html>")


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
    pdf = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).with_name("informe-coche.pdf")
    html_path = pdf.with_suffix(".html")
    html_path.write_text(construir_html(datos), encoding="utf-8")
    ok, info = a_pdf(str(html_path), str(pdf))
    if ok:
        print(f"PDF: {pdf}\nHTML: {html_path}")
    else:
        print(f"HTML: {html_path}\nNo he podido crear el PDF ({info}). Abre el HTML en el navegador y usa Imprimir → Guardar como PDF.")


if __name__ == "__main__":
    main()

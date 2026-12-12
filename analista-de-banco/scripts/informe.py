#!/usr/bin/env python3
"""Nota de análisis en español, con el aspecto de la de un banco de inversión: datos.json → HTML → PDF.

Solo usa la biblioteca estándar de Python. Para el PDF busca Chrome, Edge, Brave o Chromium y les pide que
impriman el HTML. Si no encuentra ninguno, deja el HTML: se abre en el navegador y Imprimir → Guardar como PDF.

Uso:
  python3 informe.py datos.json                         # nota-de-analista.html y .pdf al lado
  python3 informe.py datos.json nota-de-analista.pdf
Formato de datos.json: referencias/formato-datos.md. Una empresa: 6 páginas. Dos: una de comparación delante.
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

NAVY, AZUL, CELESTE, TINTA, SUAVE, LINEA, FONDO = "#0b2545", "#1f5f99", "#d9e8f5", "#16202a", "#5d6b78", "#d8dee4", "#f3f6f9"
VERDE, ROJO, AMBAR = "#1f8a5b", "#c0392b", "#c98a00"
ESC = (("pesimista", "Pesimista", ROJO), ("base", "Base", AZUL), ("optimista", "Optimista", VERDE))


def e(x):
    return html.escape("" if x is None else str(x))


def numero(n):
    try:
        return float(n)
    except (TypeError, ValueError):
        return None


def num(n, dec=1, suf=""):
    v = numero(n)
    if v is None:
        return "—" if n in (None, "") else e(n)
    s = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s + suf


def simbolo(m):
    return {"EUR": "€", "USD": "$", "GBP": "£", "GBp": "p", "CHF": "CHF", "SEK": "SEK", "DKK": "DKK"}.get(m or "EUR", m or "")


def dinero(n, m="EUR", dec=2):
    v = num(n, dec)
    return v if v == "—" else f"{v} {simbolo(m)}"


def pct(x, dec=1, signo=False):
    v = numero(x)
    if v is None:
        return "—"
    s = num(v, dec) + "\u00a0%"
    return ("+" + s) if signo and v > 0 else s


def lista(xs):
    xs = [x for x in (xs or []) if x]
    return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>" if xs else '<p class="nd">Sin dato.</p>'


def cargar_dcf(emp, base):
    v = emp.get("valoracion") or {}
    if isinstance(v.get("dcf"), dict):
        return v["dcf"]
    ruta = v.get("dcf_json")
    if ruta:
        p = (base / ruta) if not Path(ruta).is_absolute() else Path(ruta)
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    return None


def cabecera(d, emp, titulo, p, t):
    return (f'<div class="cab"><div><b>NOTA DE ANÁLISIS</b> · Renta variable · {e(emp.get("sector") or "")}</div>'
            f'<div>{e(emp.get("nombre"))} ({e(emp.get("ticker"))}) · {e(d.get("fecha"))}</div></div>'
            f'<div class="tit">{e(titulo)}</div>'), (f'<div class="pie"><span>Análisis educativo con datos públicos. No es una recomendación de inversión ni '
                                                    f'asesoramiento financiero.</span><span>{p} / {t}</span></div>')


def pagina(d, emp, titulo, cuerpo, p, t):
    cab, pie = cabecera(d, emp, titulo, p, t)
    return f'<section class="pag">{cab}<div class="cuerpo">{cuerpo}</div>{pie}</section>'


def grafico_valor(dcf, precio, mon, ancho=640):
    if not dcf or not dcf.get("escenarios"):
        return '<p class="nd">Sin valoración por DCF (ver la página de valoración).</p>'
    vals = [(lab, col, dcf["escenarios"][k]["valor_por_accion_moneda_precio"]) for k, lab, col in ESC if k in dcf["escenarios"]]
    top = max([v for _, _, v in vals] + [precio or 0]) * 1.18
    alto, x0 = 210, 20
    paso = (ancho - x0 - 10) / len(vals)
    bw = paso * 0.62
    s = [f'<svg width="100%" viewBox="0 0 {ancho} {alto + 40}" xmlns="http://www.w3.org/2000/svg">']
    for i, (lab, col, v) in enumerate(vals):
        h = alto * v / top
        x = x0 + i * paso + (paso - bw) / 2
        s.append(f'<rect x="{x}" y="{alto - h}" width="{bw}" height="{h}" fill="{col}" rx="4" opacity="0.9"/>')
        s.append(f'<text x="{x + bw / 2}" y="{alto - h - 8}" text-anchor="middle" font-size="17" font-weight="700" fill="{TINTA}">{e(dinero(v, mon))}</text>')
        s.append(f'<text x="{x + bw / 2}" y="{alto + 22}" text-anchor="middle" font-size="14" fill="{SUAVE}">{e(lab)}</text>')
    if precio:
        y = alto - alto * precio / top
        s.append(f'<line x1="10" x2="{ancho - 4}" y1="{y}" y2="{y}" stroke="{TINTA}" stroke-width="2" stroke-dasharray="7 5"/>')
        s.append(f'<text x="{ancho - 6}" y="{y - 7}" text-anchor="end" font-size="14" font-weight="700" fill="{TINTA}">Precio hoy: {e(dinero(precio, mon))}</text>')
    s.append("</svg>")
    return "".join(s)


def tabla(cabeceras, filas, resalta=None, clase="t"):
    h = "".join(f"<th>{e(c)}</th>" for c in cabeceras)
    cuerpo = ""
    for i, f in enumerate(filas):
        cl = ' class="res"' if resalta and resalta(i) else ""
        cuerpo += f"<tr{cl}>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>"
    return f'<table class="{clase}"><thead><tr>{h}</tr></thead><tbody>{cuerpo}</tbody></table>'


def pag_portada(d, emp, dcf, p, t):
    mon = emp.get("moneda_precio") or emp.get("moneda")
    claves = "".join(f'<div class="clave"><span>{i}</span>{e(c)}</div>' for i, c in enumerate(emp.get("claves") or [], 1))
    r = emp.get("resultados") or {}
    filas = [[e(x.get("concepto")), e(x.get("actual")), e(x.get("anterior")), f'<b>{e(x.get("variacion"))}</b>'] for x in (r.get("tabla") or [])[:5]]
    res = tabla(["", "Ahora", "Año anterior", "Cambio"], filas) if filas else '<p class="nd">Sin resultados.</p>'
    imp = (dcf or {}).get("crecimiento_que_descuenta_el_precio_pct")
    fechas = (emp.get("riesgos") or {}).get("fechas") or []
    fch = "".join(f'<div class="fecha"><b>{e(f.get("fecha"))}</b> {e(f.get("evento"))}{"" if f.get("confirmada", True) else " (prevista)"}</div>' for f in fechas[:3])
    cuerpo = f'''
    <div class="portada">
      <div class="emp"><div class="nom">{e(emp.get("nombre"))}</div>
        <div class="sub">{e(emp.get("ticker"))} · {e(emp.get("bolsa"))} · {e(emp.get("que_hace"))}</div></div>
      <div class="precio"><div>{e(dinero(emp.get("precio"), mon))}</div><small>cierre {e(emp.get("fecha_precio"))}</small>
        <small>Capitalización: {num(emp.get("capitalizacion_m"), 0)} M {e(simbolo(mon))}</small></div>
    </div>
    <h1 class="titular">{e(emp.get("titular"))}</h1>
    <div class="dos"><div class="col">{claves}<h3>Los últimos resultados · {e(r.get("periodo"))}</h3>{res}</div>
    <div class="col"><h3>Lo que vale según el modelo (DCF)</h3>{grafico_valor(dcf, numero(emp.get("precio")), mon, 470)}
      <div class="desc">{"Lo que descuenta el precio de hoy: que las ventas crezcan un <b>" + pct(imp) + "</b> al año durante 5 años." if imp is not None else ""}</div>
      <h3>Lo que viene</h3>{fch or '<p class="nd">Sin fechas.</p>'}</div></div>
    <div class="aviso">Sin recomendación de compra o venta ni precio objetivo: es el valor que sale del modelo con sus supuestos (página de valoración). Cambia si cambian los supuestos.</div>'''
    return pagina(d, emp, "Resumen", cuerpo, p, t)


def pag_resultados(d, emp, p, t):
    r = emp.get("resultados") or {}
    filas = [[e(x.get("concepto")), e(x.get("actual")), e(x.get("anterior")), f'<b>{e(x.get("variacion"))}</b>',
              e(x.get("esperado")) if x.get("esperado") not in (None, "") else '<span class="nd">sin consenso público</span>'] for x in r.get("tabla") or []]
    cuerpo = f'''<p class="meta">Periodo: <b>{e(r.get("periodo"))}</b> · publicados el {e(r.get("fecha_publicacion"))}
      {f'· <a href="{e(r.get("enlace"))}">fuente oficial</a>' if r.get("enlace") else ""}</p>
      {tabla(["Concepto", "Ahora", "Año anterior", "Cambio", "Lo que se esperaba"], filas) if filas else '<p class="nd">Sin dato.</p>'}
      <div class="dos"><div class="col"><h3>La guía de la empresa</h3><p>{e(r.get("guia") or "Sin guía publicada.")}</p>
      <h3>Lo que dijo la dirección</h3><p>{e(r.get("direccion") or "Sin dato.")}</p></div>
      <div class="col"><h3>La lectura del analista</h3>{lista(r.get("lectura"))}</div></div>'''
    return pagina(d, emp, "1 · Resultados (método earnings-analysis)", cuerpo, p, t)


def pag_competencia(d, emp, p, t):
    c = emp.get("competencia") or {}
    tab = c.get("tabla") or []
    cols = [("per", "PER", 1, ""), ("ev_ebitda", "VE/EBITDA", 1, ""), ("ev_ventas", "VE/ventas", 1, ""),
            ("margen_ebit", "Margen op.", 1, " %"), ("crec_ventas", "Crec. ventas", 1, " %"), ("deuda_ebitda", "Deuda/EBITDA", 1, "")]
    filas = [[("<b>" + e(x.get("empresa")) + "</b>") if x.get("es_la_empresa") else e(x.get("empresa")), e(x.get("ticker"))] +
             [num(x.get(k), dc, s) for k, _, dc, s in cols] for x in tab]
    med = c.get("mediana") or {}
    if med:
        filas.append(["<i>Mediana de los rivales</i>", ""] + [f"<i>{num(med.get(k), dc, s)}</i>" for k, _, dc, s in cols])
    resalta = lambda i: i < len(tab) and tab[i].get("es_la_empresa")
    # barras de PER
    pers = [(x.get("empresa"), numero(x.get("per")), x.get("es_la_empresa")) for x in tab if numero(x.get("per")) and 0 < numero(x.get("per")) < 200]
    svg = ""
    if pers:
        mx = max(v for _, v, _ in pers) * 1.15
        alto = 26 * len(pers) + 10
        svg = f'<svg width="100%" viewBox="0 0 640 {alto}" xmlns="http://www.w3.org/2000/svg">'
        for i, (n, v, yo) in enumerate(sorted(pers, key=lambda z: -z[1])):
            w = 420 * v / mx
            svg += (f'<text x="150" y="{i * 26 + 19}" text-anchor="end" font-size="13" fill="{TINTA}">{e(n)}</text>'
                    f'<rect x="158" y="{i * 26 + 5}" width="{w}" height="18" rx="3" fill="{AZUL if yo else "#9fb3c8"}"/>'
                    f'<text x="{164 + w}" y="{i * 26 + 19}" font-size="13" font-weight="700" fill="{TINTA}">{num(v, 1)}</text>')
        svg += "</svg>"
    cuerpo = f'''<p class="meta">Datos del {e(c.get("fecha_datos") or d.get("fecha"))} · VE = valor de empresa (capitalización + deuda neta) · PER = cuántos años de beneficio pagas</p>
      {tabla(["Empresa", "Ticker"] + [l for _, l, _, _ in cols], filas, resalta)}
      <div class="dos"><div class="col"><h3>PER: cuántos años de beneficio pagas</h3>{svg or '<p class="nd">Sin dato.</p>'}</div>
      <div class="col"><h3>Por qué estos rivales</h3><p>{e(c.get("por_que_estos") or "")}</p><h3>La lectura del analista</h3>{lista(c.get("lectura"))}</div></div>'''
    return pagina(d, emp, "2 · Competencia (método comps-analysis)", cuerpo, p, t)


def pag_valoracion(d, emp, dcf, p, t):
    v = emp.get("valoracion") or {}
    mon = emp.get("moneda_precio") or emp.get("moneda")
    if not dcf:
        cuerpo = f'<h3>Supuestos</h3>{lista(v.get("supuestos"))}<h3>La lectura del analista</h3>{lista(v.get("lectura"))}'
        return pagina(d, emp, "3 · Valoración", cuerpo, p, t)
    esc = dcf["escenarios"]
    filas = [[f'<b style="color:{col}">{lab}</b>', dinero(esc[k]["valor_por_accion_moneda_precio"], mon), pct(esc[k]["diferencia_con_precio_pct"], 1, True),
              num(esc[k]["valor_empresa"], 0), pct(esc[k]["peso_valor_terminal"] * 100, 0)] for k, lab, col in ESC if k in esc]
    pb = esc.get("base", {})
    proy = pb.get("proyeccion") or []
    pfilas = [[f"Año\u00a0{x['ano']}", num(x["ventas"], 0), pct(x["crecimiento"] * 100), pct(x["margen_ebit"] * 100), num(x["fcf"], 0), num(x["vp_fcf"], 0)] for x in proy]
    s = dcf.get("sensibilidad") or {}
    sh = ""
    if s:
        precio = numero(dcf.get("precio"))
        cab = "".join(f"<th>g {pct(g * 100)}</th>" for g in s["columnas_g"])
        rows = ""
        for i, (w, fila) in enumerate(zip(s["filas_wacc"], s["valor_por_accion"])):
            celdas = ""
            for j, val in enumerate(fila):
                centro = i == 2 and j == 2
                col = "#e8f5ee" if (val and precio and val >= precio) else "#fbecea"
                estilo = f"background:{'#bdd7ee' if centro else col};{'font-weight:800' if centro else ''}"
                celdas += f'<td style="{estilo}">{dinero(val, mon) if val else "—"}</td>'
            rows += f"<tr><th>WACC {pct(w * 100)}</th>{celdas}</tr>"
        sh = f'<table class="t sens"><thead><tr><th></th>{cab}</tr></thead><tbody>{rows}</tbody></table><p class="meta">Centro = escenario base. Verde: el modelo da más que el precio de hoy; rojo, menos.</p>'
    avisos = "".join(f'<div class="av">⚠ {e(a)}</div>' for a in dcf.get("avisos") or [])
    wd = dcf.get("wacc_detalle") or {}
    wtxt = f'WACC (lo que exige el dinero invertido) {pct(dcf.get("wacc", 0) * 100, 2)} · crecimiento a largo plazo {pct(dcf.get("crecimiento_terminal", 0) * 100, 1)}'
    if wd.get("coste_capital_propio"):
        wtxt += f' · coste del capital propio {pct(wd["coste_capital_propio"] * 100, 2)}'
    cuerpo = f'''<p class="meta">{wtxt} · cifras en millones de {e(dcf.get("moneda"))} · precio {e(dinero(dcf.get("precio"), mon))} ({e(dcf.get("fecha_precio"))})</p>
      {tabla(["Escenario", "Valor por acción", "Frente al precio", "Valor de empresa", "Peso del valor terminal"], filas)}
      <p class="desc">Lo que descuenta el precio: ventas creciendo un <b>{pct(dcf.get("crecimiento_que_descuenta_el_precio_pct"))}</b> al año durante 5 años, con los márgenes del escenario base.</p>
      {avisos}
      <div class="dos"><div class="col"><h3>Escenario base, año a año</h3>{tabla(["", "Ventas", "Crec.", "Margen op.", "Flujo libre", "Descontado"], pfilas)}
      <h3>Supuestos</h3>{lista(v.get("supuestos"))}</div>
      <div class="col"><h3>Sensibilidad: valor por acción</h3>{sh}<h3>La lectura del analista</h3>{lista(v.get("lectura"))}</div></div>'''
    return pagina(d, emp, "3 · Valoración por flujos descontados (método dcf-model)", cuerpo, p, t)


def pag_riesgos(d, emp, p, t):
    r = emp.get("riesgos") or {}
    tes = [[f"<b>{e(x.get('pilar'))}</b>", e(x.get("cifra")), e(x.get("lo_rompe"))] for x in r.get("tesis") or []]
    fch = [[f"<b>{e(f.get('fecha'))}</b>", e(f.get("evento")), "confirmada" if f.get("confirmada", True) else "prevista"] for f in r.get("fechas") or []]
    cuerpo = f'''<h3>La tesis en tres pilares</h3>{tabla(["Pilar", "La cifra", "Lo que lo rompería"], tes) if tes else '<p class="nd">Sin dato.</p>'}
      <div class="dos"><div class="col"><h3>Riesgos (el más grave primero)</h3>{lista(r.get("riesgos"))}</div>
      <div class="col"><h3>Calendario</h3>{tabla(["Fecha", "Qué", ""], fch) if fch else '<p class="nd">Sin fechas.</p>'}</div></div>'''
    return pagina(d, emp, "4 · Riesgos y fechas (métodos thesis-tracker y catalyst-calendar)", cuerpo, p, t)


def pag_fuentes(d, emp, p, t):
    fs = list(emp.get("fuentes") or [])
    for k in ("resultados", "valoracion", "riesgos"):
        fs += (emp.get(k) or {}).get("fuentes") or []
    vistos, filas = set(), []
    for f in fs:
        u = f.get("url")
        if not u or u in vistos:
            continue
        vistos.add(u)
        filas.append(f'<li><a href="{e(u)}">{e(f.get("titulo") or u)}</a> <span class="nd">{e(f.get("fecha") or "")}</span></li>')
    cuerpo = f'''<h3>Fuentes</h3><ol class="fuentes">{"".join(filas) or "<li>Sin fuentes.</li>"}</ol>
      <h3>Cómo se ha hecho</h3><p>Cuatro analistas a la vez, cada uno con el método que Anthropic publicó para bancos de inversión
      (<a href="https://github.com/anthropics/financial-services">anthropics/financial-services</a>, Apache 2.0): earnings-analysis, comps-analysis,
      dcf-model, thesis-tracker y catalyst-calendar. Las cuentas del DCF, con un script (dcf.py). Cotización y cuentas de Yahoo Finance
      (pública, no oficial), contrastadas con la empresa, la CNMV o la SEC.</p>
      <div class="aviso">Esto no es una recomendación de inversión ni asesoramiento financiero. No hay precio objetivo ni consejo de compra o venta.
      Los valores del modelo dependen de sus supuestos y pueden estar equivocados. Invertir en bolsa tiene riesgo: puedes perder parte de lo invertido.
      Antes de decidir, contrasta los datos y, si lo necesitas, habla con un asesor autorizado por la CNMV.</div>'''
    return pagina(d, emp, "Fuentes y avisos", cuerpo, p, t)


def pag_comparacion(d, emps, dcfs, t):
    filas = []
    for emp, dcf in zip(emps, dcfs):
        mon = emp.get("moneda_precio") or emp.get("moneda")
        b = ((dcf or {}).get("escenarios") or {}).get("base") or {}
        filas.append([f"<b>{e(emp.get('nombre'))}</b>", dinero(emp.get("precio"), mon), dinero(b.get("valor_por_accion_moneda_precio"), mon),
                      pct(b.get("diferencia_con_precio_pct"), 1, True), pct((dcf or {}).get("crecimiento_que_descuenta_el_precio_pct")), e(emp.get("titular"))])
    cuerpo = f'''<h1 class="titular">{e(d.get("titulo"))}</h1>
      {tabla(["Empresa", "Precio", "Valor base (DCF)", "Frente al precio", "Lo que descuenta", "Titular"], filas)}
      <h3>La comparación</h3><p>{e(d.get("comparacion"))}</p>'''
    return pagina(d, emps[0], "Comparación", cuerpo, 1, t)


CSS = f"""
@page {{ size: A4; margin: 0 }}
* {{ box-sizing: border-box }}
body {{ margin: 0; font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; color: {TINTA}; font-size: 12.5px; line-height: 1.42 }}
.pag {{ width: 210mm; height: 297mm; position: relative; page-break-after: always; overflow: hidden; padding: 0 }}
.cab {{ background: {NAVY}; color: #fff; display: flex; justify-content: space-between; padding: 9mm 14mm 5mm; font-size: 11px; letter-spacing: .3px }}
.tit {{ background: {NAVY}; color: #9cc3e6; padding: 0 14mm 6mm; font-size: 17px; font-weight: 700; border-bottom: 4px solid {AZUL} }}
.cuerpo {{ padding: 7mm 14mm 0 }}
.pie {{ position: absolute; bottom: 7mm; left: 14mm; right: 14mm; display: flex; justify-content: space-between; color: {SUAVE}; font-size: 9.5px; border-top: 1px solid {LINEA}; padding-top: 2mm }}
.portada {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1px solid {LINEA}; padding-bottom: 4mm }}
.nom {{ font-size: 30px; font-weight: 800; color: {NAVY} }}
.sub {{ color: {SUAVE}; font-size: 12px; max-width: 120mm }}
.precio {{ text-align: right }} .precio div {{ font-size: 26px; font-weight: 800; color: {NAVY} }} .precio small {{ display: block; color: {SUAVE} }}
.titular {{ font-size: 21px; line-height: 1.25; color: {NAVY}; margin: 5mm 0 4mm; font-weight: 800 }}
.dos {{ display: flex; gap: 8mm }} .col {{ flex: 1; min-width: 0 }}
h3 {{ color: {AZUL}; font-size: 13px; text-transform: uppercase; letter-spacing: .5px; margin: 5mm 0 2mm; border-bottom: 2px solid {CELESTE}; padding-bottom: 1mm }}
.clave {{ display: flex; gap: 3mm; margin: 0 0 3mm; font-size: 13px }} .clave span {{ background: {AZUL}; color: #fff; border-radius: 50%; min-width: 22px; height: 22px; text-align: center; font-weight: 800; line-height: 22px }}
table.t {{ width: 100%; border-collapse: collapse; font-size: 11.5px; margin: 1mm 0 2mm }}
table.t th {{ background: {FONDO}; color: {NAVY}; text-align: left; padding: 4px 6px; border-bottom: 2px solid {NAVY} }}
table.t td {{ padding: 4px 6px; border-bottom: 1px solid {LINEA}; white-space: normal; overflow-wrap: break-word }}
table.t tr.res td {{ background: {CELESTE}; font-weight: 700 }}
table.sens td, table.sens th {{ text-align: center; white-space: nowrap; font-size: 10.5px; padding: 4px 3px }}
.desc {{ background: {FONDO}; border-left: 4px solid {AZUL}; padding: 3mm 4mm; margin: 3mm 0 }}
.aviso {{ margin-top: 6mm; font-size: 10.5px; color: {SUAVE}; border: 1px solid {LINEA}; padding: 3mm 4mm; border-radius: 3px }}
.av {{ color: {AMBAR}; font-weight: 700; margin: 1mm 0 }}
.fecha {{ margin: 1mm 0 }} .meta {{ color: {SUAVE}; font-size: 11px; margin: 0 0 2mm }} .nd {{ color: {SUAVE}; font-style: italic }}
ul {{ margin: 0; padding-left: 5mm }} li {{ margin: 0 0 1.5mm }} a {{ color: {AZUL} }}
ol.fuentes li {{ font-size: 11px; word-break: break-all }}
"""


def construir_html(d, base):
    emps = d.get("empresas") or []
    dcfs = [cargar_dcf(x, base) for x in emps]
    dos = len(emps) > 1
    total = (1 if dos else 0) + 6 * len(emps)
    pags, p = [], 1
    if dos:
        pags.append(pag_comparacion(d, emps, dcfs, total))
        p += 1
    for emp, dcf in zip(emps, dcfs):
        pags += [pag_portada(d, emp, dcf, p, total), pag_resultados(d, emp, p + 1, total), pag_competencia(d, emp, p + 2, total),
                 pag_valoracion(d, emp, dcf, p + 3, total), pag_riesgos(d, emp, p + 4, total), pag_fuentes(d, emp, p + 5, total)]
        p += 6
    titulo = d.get("titulo") or " · ".join(x.get("nombre", "") for x in emps)
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Nota de análisis · {e(titulo)}</title>'
            f"<style>{CSS}</style></head><body>{''.join(pags)}</body></html>")


def buscar_navegador():
    candidatos = []
    sistema = platform.system()
    if sistema == "Darwin":
        candidatos += [f"/Applications/{a}.app/Contents/MacOS/{a}" for a in ("Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium")]
    elif sistema == "Windows":
        for b in (os.environ.get("PROGRAMFILES", r"C:\Program Files"), os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), os.environ.get("LOCALAPPDATA", "")):
            candidatos += [os.path.join(b, r"Google\Chrome\Application\chrome.exe"), os.path.join(b, r"Microsoft\Edge\Application\msedge.exe"),
                           os.path.join(b, r"BraveSoftware\Brave-Browser\Application\brave.exe")]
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
        cmd = [nav, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", f"--user-data-dir={perfil}",
               "--no-pdf-header-footer", "--print-to-pdf-no-header", f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()]
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        except subprocess.TimeoutExpired:
            return False, "El navegador tardó demasiado."
    return os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 5000, nav


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = Path(sys.argv[1])
    datos = json.loads(src.read_text(encoding="utf-8"))
    if "empresas" not in datos:
        datos = {"fecha": datos.get("fecha"), "empresas": [datos]}
    pdf = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_name("nota-de-analista.pdf")
    html_path = pdf.with_suffix(".html")
    html_path.write_text(construir_html(datos, src.parent), encoding="utf-8")
    ok, info = a_pdf(str(html_path), str(pdf))
    print(f"PDF: {pdf}\nHTML: {html_path}" if ok else f"HTML: {html_path}\nNo he podido crear el PDF ({info}). Abre el HTML en el navegador y usa Imprimir → Guardar como PDF.")


if __name__ == "__main__":
    main()

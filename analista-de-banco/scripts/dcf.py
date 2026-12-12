#!/usr/bin/env python3
"""Valoración por flujos de caja descontados (DCF), con el método de la skill dcf-model de Anthropic.

Solo usa la biblioteca estándar. Hace las cuentas con código (nunca de cabeza):
  - 5 años de proyección por escenario (pesimista, base y optimista): ventas, margen operativo (EBIT),
    impuestos, amortizaciones, inversión (capex) y circulante → flujo de caja libre.
  - Coste del capital (WACC) con CAPM: tipo sin riesgo + beta × prima de mercado; deuda después de impuestos.
  - Convención de mitad de año (0,5; 1,5; …), valor terminal con crecimiento perpetuo (g < WACC).
  - Puente: valor de empresa − deuda neta = valor de las acciones ÷ número de acciones = valor por acción.
  - Tabla de sensibilidad 5×5 (WACC × g), con el escenario base en el centro.
  - «Lo que descuenta el precio»: el crecimiento anual de ventas que hace que el DCF dé justo el precio de hoy.

Uso:
  python3 dcf.py valoracion-TICKER.json            # escribe dcf-TICKER.json al lado y enseña el resumen
  python3 dcf.py valoracion-TICKER.json --excel    # además, dcf-TICKER.xlsx con las fórmulas vivas

Formato de valoracion-TICKER.json: referencias/formato-datos.md (todas las cifras en millones de la moneda
de los informes; el precio, en la moneda en que cotiza; si son distintas, "tipo_cambio" = unidades de la
moneda de cotización por cada unidad de la moneda de los informes).
"""
import json
import sys
from pathlib import Path

ESC = ("pesimista", "base", "optimista")


def wacc_de(w, cap, deuda_neta):
    if "wacc" in w and w["wacc"]:
        return float(w["wacc"]), {"wacc_dado": w["wacc"]}
    ke = w["tipo_sin_riesgo"] + w["beta"] * w["prima_mercado"]
    kd = w.get("coste_deuda", w["tipo_sin_riesgo"] + 0.01) * (1 - w.get("impuestos", 0.25))
    dn = max(deuda_neta, 0.0)  # con caja neta, todo es capital propio (WACC = coste del capital)
    ev = cap + dn
    peso_e, peso_d = (cap / ev, dn / ev) if ev > 0 else (1.0, 0.0)
    return ke * peso_e + kd * peso_d, {"coste_capital_propio": round(ke, 4), "coste_deuda_despues_impuestos": round(kd, 4),
                                     "peso_acciones": round(peso_e, 4), "peso_deuda": round(peso_d, 4)}


def proyectar(base, e, anos=5):
    v = base["ventas"]
    filas, prev = [], v
    for i in range(anos):
        g = e["crecimiento_ventas"][i]
        ventas = prev * (1 + g)
        ebit = ventas * e["margen_ebit"][i]
        nopat = ebit * (1 - e.get("impuestos", base.get("impuestos", 0.25)))
        da = ventas * e.get("amortizaciones_pct_ventas", base.get("amortizaciones_pct_ventas", 0.04))
        capex = ventas * e.get("capex_pct_ventas", base.get("capex_pct_ventas", 0.05))
        circ = (ventas - prev) * e.get("circulante_pct_cambio_ventas", base.get("circulante_pct_cambio_ventas", 0.0))
        fcf = nopat + da - capex - circ
        filas.append({"ano": i + 1, "ventas": ventas, "crecimiento": g, "ebit": ebit, "margen_ebit": e["margen_ebit"][i],
                      "nopat": nopat, "amortizaciones": da, "capex": capex, "circulante": circ, "fcf": fcf})
        prev = ventas
    return filas


def valorar(filas, wacc, g, deuda_neta, acciones, otros=0.0):
    if g >= wacc:
        raise SystemExit(f"El crecimiento terminal ({g:.2%}) tiene que ser menor que el WACC ({wacc:.2%}).")
    pv = 0.0
    for f in filas:
        per = f["ano"] - 0.5
        f["factor"] = 1 / (1 + wacc) ** per
        f["vp_fcf"] = f["fcf"] * f["factor"]
        pv += f["vp_fcf"]
    ult = filas[-1]
    vt = ult["fcf"] * (1 + g) / (wacc - g)
    vp_vt = vt / (1 + wacc) ** (ult["ano"] - 0.5)
    ev = pv + vp_vt
    eq = ev - deuda_neta - otros
    return {"vp_flujos": pv, "valor_terminal": vt, "vp_valor_terminal": vp_vt, "valor_empresa": ev,
            "peso_valor_terminal": vp_vt / ev if ev else None, "valor_acciones": eq, "valor_por_accion": eq / acciones}


def precio_en_informes(d):
    return d["precio"] / d.get("tipo_cambio", 1.0)


def crecimiento_implicito(d, e_base, wacc, g):
    """Crecimiento anual de ventas (igual los 5 años, con los márgenes del escenario base) que da el precio de hoy."""
    objetivo = precio_en_informes(d)
    lo, hi = -0.30, 0.80
    for _ in range(80):
        mid = (lo + hi) / 2
        e = dict(e_base, crecimiento_ventas=[mid] * 5)
        v = valorar(proyectar(d["base"], e), wacc, g, d["deuda_neta"], d["acciones"], d.get("otros_ajustes", 0))["valor_por_accion"]
        lo, hi = (mid, hi) if v < objetivo else (lo, mid)
    return (lo + hi) / 2


def excel(d, res, ruta):
    """Escribe un .xlsx mínimo (sin librerías) con el escenario base y fórmulas vivas."""
    import zipfile
    from xml.sax.saxutils import escape
    b = d["base"]; e = d["escenarios"]["base"]; w = res["wacc"]; g = d["crecimiento_terminal"]
    filas = []  # (fila, [(col, valor_o_formula, es_formula)])
    def f(r, cells): filas.append((r, cells))
    cols = "BCDEFG"
    f(1, [("A", f"DCF · {d.get('nombre', d['ticker'])} · escenario base (millones de {d.get('moneda', '')})", False)])
    f(2, [("A", "Supuestos en azul: cámbialos y todo se recalcula. No es una recomendación de inversión.", False)])
    f(4, [("A", "WACC", False), ("B", round(w, 6), False)])
    f(5, [("A", "Crecimiento terminal (g)", False), ("B", g, False)])
    f(6, [("A", "Deuda neta", False), ("B", d["deuda_neta"], False)])
    f(7, [("A", "Acciones (millones)", False), ("B", d["acciones"], False)])
    f(8, [("A", "Impuestos", False), ("B", e.get("impuestos", b.get("impuestos", 0.25)), False)])
    f(9, [("A", "Amortizaciones % ventas", False), ("B", e.get("amortizaciones_pct_ventas", b.get("amortizaciones_pct_ventas", 0.04)), False)])
    f(10, [("A", "Capex % ventas", False), ("B", e.get("capex_pct_ventas", b.get("capex_pct_ventas", 0.05)), False)])
    f(11, [("A", "Circulante % del aumento de ventas", False), ("B", e.get("circulante_pct_cambio_ventas", b.get("circulante_pct_cambio_ventas", 0.0)), False)])
    f(13, [("A", "Año", False)] + [(cols[i], i, False) for i in range(6)])
    f(14, [("A", "Crecimiento de ventas", False)] + [(cols[i + 1], e["crecimiento_ventas"][i], False) for i in range(5)])
    f(15, [("A", "Ventas", False), ("B", b["ventas"], False)] + [(cols[i + 1], f"{cols[i]}15*(1+{cols[i + 1]}14)", True) for i in range(5)])
    f(16, [("A", "Margen EBIT", False)] + [(cols[i + 1], e["margen_ebit"][i], False) for i in range(5)])
    f(17, [("A", "EBIT", False)] + [(c, f"{c}15*{c}16", True) for c in cols[1:]])
    f(18, [("A", "Flujo de caja libre", False)] + [
        (cols[i + 1], f"{cols[i + 1]}17*(1-$B$8)+{cols[i + 1]}15*$B$9-{cols[i + 1]}15*$B$10-({cols[i + 1]}15-{cols[i]}15)*$B$11", True) for i in range(5)])
    f(19, [("A", "Factor de descuento (mitad de año)", False)] + [(cols[i + 1], f"1/(1+$B$4)^({cols[i + 1]}13-0.5)", True) for i in range(5)])
    f(20, [("A", "Valor presente del flujo", False)] + [(c, f"{c}18*{c}19", True) for c in cols[1:]])
    f(22, [("A", "Suma de flujos descontados", False), ("B", "SUM(C20:G20)", True)])
    f(23, [("A", "Valor terminal", False), ("B", "G18*(1+B5)/(B4-B5)", True)])
    f(24, [("A", "Valor terminal descontado", False), ("B", "B23*G19", True)])
    f(25, [("A", "Valor de empresa", False), ("B", "B22+B24", True)])
    f(26, [("A", "Valor de las acciones", False), ("B", "B25-B6", True)])
    f(27, [("A", "Valor por acción (moneda de los informes)", False), ("B", "B26/B7", True)])
    f(28, [("A", "Precio de hoy (moneda de los informes)", False), ("B", round(precio_en_informes(d), 4), False)])
    f(29, [("A", "Diferencia con el precio", False), ("B", "B27/B28-1", True)])

    def celda(ref, v, formula):
        if formula:
            return f'<c r="{ref}"><f>{escape(v)}</f></c>'
        if isinstance(v, (int, float)):
            return f'<c r="{ref}"><v>{v}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(v))}</t></is></c>'
    hoja = "".join(f'<row r="{r}">' + "".join(celda(f"{c}{r}", v, fo) for c, v, fo in cells) + "</row>" for r, cells in filas)
    ws = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<cols><col min="1" max="1" width="42" customWidth="1"/><col min="2" max="7" width="14" customWidth="1"/></cols>'
          f'<sheetData>{hoja}</sheetData></worksheet>')
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr("xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="DCF" sheetId="1" r:id="rId1"/></sheets><calcPr fullCalcOnLoad="1"/></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", ws)


def es(x, dec=1):
    return f"{x * 100:.{dec}f}".replace(".", ",") + " %"


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    ruta = Path(sys.argv[1])
    d = json.loads(ruta.read_text(encoding="utf-8"))
    cap = precio_en_informes(d) * d["acciones"]
    wacc, wdet = wacc_de(d["wacc"], cap, d["deuda_neta"])
    g = d["crecimiento_terminal"]
    out = {"ticker": d["ticker"], "nombre": d.get("nombre"), "moneda": d.get("moneda"), "precio": d["precio"],
           "moneda_precio": d.get("moneda_precio", d.get("moneda")), "fecha_precio": d.get("fecha_precio"),
           "wacc": round(wacc, 4), "wacc_detalle": wdet, "crecimiento_terminal": g, "escenarios": {}, "avisos": []}
    for nombre in ESC:
        e = d["escenarios"].get(nombre)
        if not e:
            continue
        filas = proyectar(d["base"], e)
        v = valorar(filas, wacc, g, d["deuda_neta"], d["acciones"], d.get("otros_ajustes", 0))
        v["valor_por_accion_moneda_precio"] = v["valor_por_accion"] * d.get("tipo_cambio", 1.0)
        v["diferencia_con_precio_pct"] = (v["valor_por_accion_moneda_precio"] / d["precio"] - 1) * 100
        out["escenarios"][nombre] = {"proyeccion": [{k: round(x, 4) if isinstance(x, float) else x for k, x in f.items()} for f in filas],
                                     **{k: round(x, 4) if isinstance(x, float) else x for k, x in v.items()}}
    base = d["escenarios"]["base"]
    # Sensibilidad 5×5: WACC ±1 punto (pasos de 0,5) × g ±1 punto (pasos de 0,5), centro = base
    ws = [round(wacc + k * 0.005, 4) for k in (-2, -1, 0, 1, 2)]
    gs = [round(g + k * 0.005, 4) for k in (-2, -1, 0, 1, 2)]
    tabla = []
    for wv in ws:
        fila = []
        for gv in gs:
            if gv >= wv:
                fila.append(None)
                continue
            vv = valorar(proyectar(d["base"], base), wv, gv, d["deuda_neta"], d["acciones"], d.get("otros_ajustes", 0))
            fila.append(round(vv["valor_por_accion"] * d.get("tipo_cambio", 1.0), 2))
        tabla.append(fila)
    out["sensibilidad"] = {"filas_wacc": ws, "columnas_g": gs, "valor_por_accion": tabla,
                           "nota": "centro = escenario base; valor por acción en la moneda en que cotiza"}
    imp = crecimiento_implicito(d, base, wacc, g)
    out["crecimiento_que_descuenta_el_precio_pct"] = round(imp * 100, 1)
    pb = out["escenarios"]["base"]
    if pb["peso_valor_terminal"] and pb["peso_valor_terminal"] > 0.75:
        out["avisos"].append(f"El valor terminal es el {es(pb['peso_valor_terminal'], 0)} del valor de empresa: el resultado depende mucho de lo que pase después del año 5.")
    hist = d["base"].get("crecimiento_ventas_historico")
    if hist is not None and imp > max(hist, 0) + 0.05:
        out["avisos"].append(f"Para justificar el precio, las ventas tendrían que crecer un {es(imp)} al año, muy por encima de su historia ({es(hist)}).")
    sal = ruta.with_name(f"dcf-{d['ticker'].replace('/', '_')}.json")
    sal.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    mp = out["moneda_precio"] or ""
    print(f"{d.get('nombre', d['ticker'])} · precio {d['precio']} {mp} ({d.get('fecha_precio', 's/f')}) · WACC {wacc:.2%} · g {g:.2%}")
    for n in ESC:
        if n in out["escenarios"]:
            x = out["escenarios"][n]
            print(f"  {n:9s}: {x['valor_por_accion_moneda_precio']:,.2f} {mp} por acción ({x['diferencia_con_precio_pct']:+.1f} % frente al precio) · valor terminal {x['peso_valor_terminal']:.0%} del total")
    print(f"  Lo que descuenta el precio: ventas creciendo un {imp:.1%} al año durante 5 años (con los márgenes del escenario base)")
    for a in out["avisos"]:
        print("  ⚠️ ", a)
    print(f"  → {sal}")
    if "--excel" in sys.argv:
        x = sal.with_suffix(".xlsx")
        excel(d, {"wacc": wacc}, x)
        print(f"  → {x} (escenario base, fórmulas vivas)")


if __name__ == "__main__":
    main()

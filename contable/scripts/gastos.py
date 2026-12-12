#!/usr/bin/env python3
"""Cuentas y Excel de la skill /contable (gastos de un autónomo en España).

  python3 gastos.py revisar gastos.json            → comprueba cada documento (IVA, NIF, duplicados…) y escribe revision.json al lado
  python3 gastos.py excel decision.json gastos.xlsx → hace el Excel para el gestor (Resumen, Gastos, Para revisar, Mensajes y RECIBIDAS_GASTOS)

Solo librería estándar. Formatos de los .json en referencias/formato-datos.md.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import xlsx  # noqa: E402

TIPOS_IVA = {0, 4, 10, 21}
UE = {"AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "EL", "GR", "FI", "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"}
CATEGORIAS = {  # códigos del libro registro de la AEAT (plantilla oficial de libros unificados, 2026)
    "G01": "Compra de existencias", "G03": "Otros consumos de explotación", "G11": "Manutención del titular (art. 30.2.5.ª c LIRPF)",
    "G12": "Arrendamientos y cánones", "G13": "Reparaciones y conservación", "G17": "Telefonía e internet",
    "G19": "Servicios de profesionales independientes", "G20": "Primas de seguros", "G22": "Otros servicios exteriores",
    "G26": "Otros tributos deducibles", "G24": "Otros gastos financieros", "G37": "Otros conceptos deducibles",
    "G45": "Seguridad Social del titular", "GY4": "Suministros", "G31": "Amortización equipos informáticos",
}
ESTADOS = {
    "listo": ("Listo", "Entra entero"), "revisar": ("Revisar", "Falta un dato o una decisión"),
    "no": ("No entra", "No es deducible o no vale como factura"), "duplicado": ("Duplicado", "Ya está en la lista"),
    "ilegible": ("Ilegible", "No se lee bien: hace falta otra foto"),
}


def euros(x):
    return f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def r2(x):
    return round(x + 1e-9, 2) if x is not None else None


def limpia_nif(n):
    return re.sub(r"[^A-Z0-9]", "", (n or "").upper())


def nif_valido(n):
    """Comprueba DNI, NIE y CIF españoles (letra o dígito de control). Devuelve None si no es español."""
    n = limpia_nif(n)
    if n.startswith("ES"):
        n = n[2:]
    letras = "TRWAGMYFPDXBNJZSQVHLCKE"
    if re.fullmatch(r"\d{8}[A-Z]", n):
        return letras[int(n[:8]) % 23] == n[8]
    if re.fullmatch(r"[XYZ]\d{7}[A-Z]", n):
        return letras[int(str("XYZ".index(n[0])) + n[1:8]) % 23] == n[8]
    if re.fullmatch(r"[ABCDEFGHJNPQRSUVW]\d{7}[0-9A-J]", n):
        d = [int(c) for c in n[1:8]]
        a = d[1] + d[3] + d[5]
        b = sum((x * 2) // 10 + (x * 2) % 10 for x in (d[0], d[2], d[4], d[6]))
        c = (10 - (a + b) % 10) % 10
        return n[8] in (str(c), "JABCDEFGHI"[c])
    return None


def fecha(s):
    try:
        return dt.date.fromisoformat(s)
    except Exception:
        return None


# ───────────────────────────── revisar ─────────────────────────────
def revisar(ruta):
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    tit = datos.get("titular", {})
    nif_tit = limpia_nif(tit.get("nif"))
    nif_tit = nif_tit[2:] if nif_tit.startswith("ES") else nif_tit
    periodo = datos.get("periodo", "")
    hoy = dt.date.today()
    vistos = {}
    salida = []
    for d in datos["documentos"]:
        av = []
        did = d.get("id")
        tipo_doc = d.get("tipo_doc", "")
        lineas = d.get("lineas_iva") or []
        total = d.get("total")
        pais = (d.get("pais_emisor") or "ES").upper()
        if not d.get("legible", True) or total is None:
            av.append(("ILEGIBLE", "No se lee el importe o un dato clave. No lo inventes: pide otra foto o el dato."))
        # IVA: rehacer cuentas
        base_t = cuota_t = 0.0
        calculadas = []
        for ln in lineas:
            t = ln.get("tipo")
            b, c = ln.get("base"), ln.get("cuota")
            if t is None:
                continue
            if t not in TIPOS_IVA:
                av.append(("TIPO_RARO", f"Tipo de IVA del {t} %: los tipos de 2026 son 21, 10 y 4 % (y algunos temporales de energía). Compruébalo."))
            if b is None and c is None and ln.get("con_iva") is not None:
                b = r2(ln["con_iva"] / (1 + t / 100))
                c = r2(ln["con_iva"] - b)
                ln["calculado"] = True
            elif b is None and total is not None and len(lineas) == 1:
                b = r2(total / (1 + t / 100))
                c = r2(total - b)
                ln["calculado"] = True
            if b is not None:
                bien = r2(b * t / 100)
                if c is not None and abs(bien - c) > 0.011:
                    av.append(("CUENTA_IVA", f"La cuota de IVA está mal calculada: {euros(b)} × {t} % = {euros(bien)}, y la factura pone {euros(c)} (diferencia de {euros(abs(c - bien))}). Hay que pedir una factura rectificativa (RF art. 15.2)."))
                if c is None:
                    c = bien
                base_t += b
                cuota_t += c
                calculadas.append({"tipo": t, "base": r2(b), "cuota": r2(c), "cuota_correcta": bien, "calculado": ln.get("calculado", False)})
        if total is not None and calculadas and abs(r2(base_t + cuota_t) - total) > 0.02 and not any(a[0] == "CUENTA_IVA" for a in av):
            av.append(("TOTAL_NO_CUADRA", f"Base + IVA = {euros(base_t + cuota_t)} y el total pone {euros(total)}."))
        # NIF del emisor y del destinatario
        nif_e = limpia_nif(d.get("nif_emisor"))
        if not nif_e:
            av.append(("SIN_NIF_EMISOR", "No tiene el NIF de quien lo emite: no vale como factura ni como ticket (RF arts. 6.1.d y 7.1.d). Pide una factura."))
        elif pais == "ES" and nif_valido(nif_e) is False:
            av.append(("NIF_EMISOR_RARO", f"El NIF del emisor ({nif_e}) no pasa la comprobación de la letra o el dígito de control. Revísalo en la foto."))
        nif_d = limpia_nif(d.get("nif_destinatario"))
        nif_d = nif_d[2:] if nif_d.startswith("ES") else nif_d
        if nif_d and nif_tit and nif_d != nif_tit:
            av.append(("OTRO_DESTINATARIO", f"La factura está a nombre de otra persona ({d.get('destinatario') or 'otro NIF'}): no te sirve ni para el IVA ni como justificante. Pide que la rehagan a tu nombre."))
        if not nif_d and pais == "ES" and tipo_doc in ("ticket", "factura_simplificada"):
            av.append(("TICKET_SIN_TUS_DATOS", "Es un ticket sin tu NIF ni tu domicilio: el IVA no se puede deducir (RF art. 7.2; LIVA art. 97). Para el IVA, pide la factura con tus datos."))
        if tipo_doc in ("ticket", "factura_simplificada") and total is not None and total > 400:
            av.append(("SIMPLIFICADA_ALTA", "Ticket de más de 400 €: solo vale en ciertos sectores (hasta 3.000 €) (RF art. 4)."))
        # extranjero sin IVA → inversión del sujeto pasivo
        isp = None
        if pais != "ES" and (not calculadas or all(x["cuota"] == 0 for x in calculadas)):
            b = total if total is not None else 0.0
            isp = {"base": r2(b), "tipo": 21, "cuota": r2(b * 0.21), "ue": pais in UE}
            if pais in UE:
                av.append(("ISP_UE", f"Proveedor de la UE ({pais}) sin IVA: inversión del sujeto pasivo. Te toca declarar tú el IVA ({euros(isp['cuota'])} al 21 %) en el 303, casillas 10-11, y deducirlo en las 36-37 si el gasto es de la actividad (sale neutro); y va al modelo 349."))
            else:
                av.append(("ISP_FUERA_UE", f"Proveedor de fuera de la UE ({pais}) sin IVA: inversión del sujeto pasivo, casillas 12-13 del 303 ({euros(isp['cuota'])} al 21 %). Dónde se deduce: pregúntalo a tu gestor."))
        # duplicados
        f = fecha(d.get("fecha", ""))
        claves = []
        num = re.sub(r"[^A-Z0-9]", "", (d.get("numero") or "").upper())
        if nif_e and num:
            claves.append(("num", nif_e, num))
        if total is not None and f:
            claves.append(("imp", nif_e or (d.get("emisor") or "").lower(), f.isoformat(), r2(total)))
        dup = None
        for k in claves:
            if k in vistos:
                dup = vistos[k]
                break
        if dup:
            av.append(("DUPLICADO", f"Es el mismo documento que el {dup} (mismo emisor y {'número' if claves and claves[0][0] == 'num' else 'fecha e importe'}): cuéntalo una sola vez."))
        else:
            for k in claves:
                vistos[k] = did
        # fechas
        if f and periodo and f.strftime("%Y-%m") != periodo:
            av.append(("FUERA_DE_PERIODO", f"Fecha {f.strftime('%d-%m-%Y')}: no es del periodo {periodo}."))
        if f and f > hoy:
            av.append(("FECHA_FUTURA", "La fecha es posterior a hoy."))
        salida.append({"id": did, "archivo": d.get("archivo"), "emisor": d.get("emisor"), "total": total,
                       "iva": calculadas, "base_total": r2(base_t), "cuota_total": r2(cuota_t), "isp": isp,
                       "duplicado_de": dup, "avisos": [{"codigo": a, "texto": t} for a, t in av]})
    out = Path(ruta).with_name("revision.json")
    out.write_text(json.dumps({"titular": tit, "periodo": periodo, "documentos": salida}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Revisados {len(salida)} documentos → {out.name}")
    for s in salida:
        cab = f"[{s['id']}] {s['emisor'] or '¿?'} · {euros(s['total']) if s['total'] is not None else 'importe ilegible'}"
        if s["iva"]:
            cab += " · " + ", ".join(f"base {euros(x['base'])} al {x['tipo']} % = {euros(x['cuota'])}{' (calculada)' if x['calculado'] else ''}" for x in s["iva"])
        print(cab)
        for a in s["avisos"]:
            print(f"    · {a['codigo']}: {a['texto']}")
        if not s["avisos"]:
            print("    · sin avisos de forma (falta decidir si desgrava)")


# ───────────────────────────── excel ─────────────────────────────
def excel(ruta, salida):
    D = json.loads(Path(ruta).read_text(encoding="utf-8"))
    tit = D.get("titular", {})
    docs = D["documentos"]
    errores = []
    for d in docs:
        d["estado"] = d.get("estado", "revisar")
        if d["estado"] not in ESTADOS:
            errores.append(f"{d.get('id')}: estado «{d['estado']}» no válido ({', '.join(ESTADOS)})")
        for k in ("iva_deducible", "gasto_deducible"):
            d[k] = r2(d.get(k) or 0.0)
        if d["estado"] in ("no", "duplicado", "ilegible") and (d["iva_deducible"] or d["gasto_deducible"]):
            errores.append(f"{d.get('id')}: estado «{d['estado']}» con importes deducibles")
        if d.get("cuota") is not None and d["iva_deducible"] > (d.get("cuota") or 0) + 0.01 and not d.get("isp"):
            errores.append(f"{d.get('id')}: IVA deducible mayor que la cuota")
        if d.get("categoria") and d["categoria"] not in CATEGORIAS:
            errores.append(f"{d.get('id')}: categoría {d['categoria']} desconocida (usa una de: {', '.join(CATEGORIAS)})")
    if errores:
        print("No hago el Excel; corrige decision.json:\n  " + "\n  ".join(errores))
        sys.exit(1)

    L = xlsx.Libro()
    E = L.estilos
    EUR = '#,##0.00 "€"'
    FEC = "dd/mm/yyyy"
    PCT = '0" %"'
    C_TIT, C_OSC, C_GRIS = "1F2937", "374151", "F3F4F6"
    COL = {"listo": ("DCFCE7", "166534"), "revisar": ("FEF3C7", "92400E"), "no": ("FEE2E2", "991B1B"),
           "duplicado": ("E5E7EB", "374151"), "ilegible": ("EDE9FE", "5B21B6")}
    s_tit = E.estilo(negrita=True, tam=20, color=C_TIT)
    s_sub = E.estilo(tam=11, color="6B7280")
    s_cab = E.estilo(negrita=True, color="FFFFFF", fondo=C_OSC, borde=True, h="center", ajustar=True)
    s_txt = E.estilo(borde=True, ajustar=True, v="top")
    s_txtc = E.estilo(borde=True, h="center", v="top")
    s_eur = E.estilo(borde=True, formato=EUR, v="top")
    s_eurb = E.estilo(borde=True, formato=EUR, negrita=True, fondo=C_GRIS)
    s_fec = E.estilo(borde=True, formato=FEC, h="center", v="top")
    s_pct = E.estilo(borde=True, formato=PCT, h="center", v="top")
    s_lab = E.estilo(negrita=True, borde=True, fondo=C_GRIS)
    s_bigl = E.estilo(tam=11, color="6B7280", fondo="F9FAFB", borde=True, ajustar=True)
    s_bign = E.estilo(negrita=True, tam=18, formato=EUR, fondo="F9FAFB", borde=True, h="left")
    s_bigc = E.estilo(negrita=True, tam=18, fondo="F9FAFB", borde=True, h="left")
    s_nota = E.estilo(cursiva=True, color="6B7280", ajustar=True, v="top")
    s_est = {k: E.estilo(negrita=True, color=c[1], fondo=c[0], borde=True, h="center", v="top") for k, c in COL.items()}

    def fecha_o_txt(s):
        return fecha(s) or (s or "")

    validos = [d for d in docs if d["estado"] == "listo"]
    pend = [d for d in docs if d["estado"] in ("revisar", "ilegible")]
    fuera = [d for d in docs if d["estado"] == "no"]
    dups = [d for d in docs if d["estado"] == "duplicado"]
    tot_iva = r2(sum(d["iva_deducible"] for d in docs))
    tot_gasto = r2(sum(d["gasto_deducible"] for d in docs))
    tot_pagado = r2(sum((d.get("total") or 0) for d in docs if d["estado"] != "duplicado"))
    isp = [d for d in docs if d.get("isp")]
    periodo = D.get("periodo", "")
    try:
        nom_mes = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"][int(periodo[5:7]) - 1] + " de " + periodo[:4]
    except Exception:
        nom_mes = periodo

    # ── Resumen
    h = L.hoja("Resumen")
    h.color_pestana = "111827"
    h.anchos = {1: 2, 2: 46, 3: 20, 4: 4, 5: 34, 6: 22}
    h.pon(2, 2, f"Gastos de {nom_mes}", s_tit)
    h.altos[2] = 30
    h.pon(3, 2, f"{tit.get('actividad', '')} · {tit.get('tipo', '')} · preparado el {dt.date.today().strftime('%d-%m-%Y')} para el gestor".strip(" ·"), s_sub)
    tiles = [("Documentos recibidos", len(docs), False), ("Listos para el gestor", len(validos), False),
             ("Para revisar (te falta algo)", len(pend), False), ("No entran", len(fuera), False),
             ("Duplicados quitados", len(dups), False), ("Total pagado (sin duplicados)", tot_pagado, True),
             ("IVA que puedes deducir (303)", tot_iva, True), ("Gasto deducible (130 y renta)", tot_gasto, True)]
    for i, (lab, val, eur) in enumerate(tiles):
        f0 = 5 + (i // 2) * 3
        c0 = 2 if i % 2 == 0 else 5
        h.pon(f0, c0, lab, s_bigl)
        h.pon(f0, c0 + 1, None, s_bigl)
        h.pon(f0 + 1, c0, val, s_bign if eur else s_bigc)
        h.pon(f0 + 1, c0 + 1, None, s_bigc)
        h.combina(f0, c0, f0, c0 + 1)
        h.combina(f0 + 1, c0, f0 + 1, c0 + 1)
        h.altos[f0 + 1] = 30
    f = 18
    h.pon(f, 2, "IVA deducible por tipo", s_cab)
    h.pon(f, 3, "Importe", s_cab)
    por_tipo = {}
    for d in docs:
        if d["iva_deducible"]:
            t = (d.get("isp") or {}).get("tipo") or d.get("tipo_iva")
            t = 21 if t is None else t
            por_tipo[t] = por_tipo.get(t, 0) + d["iva_deducible"]
    for t in sorted(por_tipo, reverse=True):
        f += 1
        h.pon(f, 2, f"IVA al {t} %", s_lab)
        h.pon(f, 3, r2(por_tipo[t]), s_eur)
    f += 2
    h.pon(f, 2, "Gasto deducible por categoría", s_cab)
    h.pon(f, 3, "Importe", s_cab)
    por_cat = {}
    for d in docs:
        if d["gasto_deducible"]:
            k = d.get("categoria") or "G22"
            por_cat[k] = por_cat.get(k, 0) + d["gasto_deducible"]
    for k in sorted(por_cat, key=lambda x: -por_cat[x]):
        f += 1
        h.pon(f, 2, f"{k} · {CATEGORIAS.get(k, '')}", s_lab)
        h.pon(f, 3, r2(por_cat[k]), s_eur)
    if isp:
        f += 2
        h.pon(f, 2, "Inversión del sujeto pasivo (extranjero sin IVA)", s_cab)
        h.pon(f, 3, "IVA a declarar", s_cab)
        for d in isp:
            f += 1
            h.pon(f, 2, f"{d.get('emisor')} ({d.get('pais_emisor')})", s_lab)
            h.pon(f, 5, d["isp"].get("casillas", ""), s_nota)
            h.pon(f, 3, d["isp"].get("cuota"), s_eur)
    f += 2
    for s in D.get("supuestos", []):
        h.pon(f, 2, "He supuesto: " + s, s_nota)
        h.combina(f, 2, f, 6)
        h.altos[f] = 30
        f += 1
    h.pon(f + 1, 2, "No es asesoramiento fiscal: es una preparación para que tu gestor lo revise. Normas comprobadas en el BOE y la AEAT (ver la hoja «Para revisar»).", s_nota)
    h.combina(f + 1, 2, f + 1, 6)
    h.altos[f + 1] = 30

    # ── Gastos (todo, con su estado)
    g = L.hoja("Gastos")
    g.color_pestana = "2563EB"
    cab = ["Nº", "Fecha", "Proveedor", "NIF", "Nº factura", "Documento", "Concepto", "Categoría", "Base", "% IVA", "Cuota IVA", "Total",
           "IVA deducible", "Gasto deducible", "Estado", "Qué pasa", "Archivo"]
    g.anchos = {1: 5, 2: 11, 3: 26, 4: 13, 5: 17, 6: 15, 7: 30, 8: 24, 9: 11, 10: 7, 11: 11, 12: 11, 13: 12, 14: 13, 15: 11, 16: 46, 17: 30}
    g.fila(1, cab, s_cab)
    g.altos[1] = 32
    g.inmovil = (2, 4)
    tdoc = {"ticket": "Ticket", "factura_simplificada": "Ticket", "factura_completa": "Factura", "factura_extranjera": "Factura extranjera", "otro": "Otro"}
    for i, d in enumerate(docs, start=2):
        cat = d.get("categoria")
        g.fila(i, [d.get("id"), fecha_o_txt(d.get("fecha")), d.get("emisor"), d.get("nif_emisor"), d.get("numero"),
                   tdoc.get(d.get("tipo_doc"), d.get("tipo_doc")), d.get("concepto"), f"{cat} · {CATEGORIAS.get(cat, '')}" if cat else "",
                   d.get("base"), d.get("tipo_iva"), d.get("cuota"), d.get("total"), d["iva_deducible"], d["gasto_deducible"],
                   ESTADOS[d["estado"]][0], d.get("motivo", ""), d.get("archivo", "")],
              [s_txtc, s_fec, s_txt, s_txt, s_txt, s_txt, s_txt, s_txt, s_eur, s_pct, s_eur, s_eur, s_eur, s_eur, s_est[d["estado"]], s_txt, s_txt])
    n = len(docs) + 2
    g.fila(n, ["", "", "TOTAL", "", "", "", "", "", f"=SUBTOTAL(9,I2:I{n - 1})", "", f"=SUBTOTAL(9,K2:K{n - 1})", f"=SUBTOTAL(9,L2:L{n - 1})",
               f"=SUBTOTAL(9,M2:M{n - 1})", f"=SUBTOTAL(9,N2:N{n - 1})", "", "Los totales cambian si filtras por Estado.", ""],
           [s_lab, s_lab, s_lab, s_lab, s_lab, s_lab, s_lab, s_lab, s_eurb, s_lab, s_eurb, s_eurb, s_eurb, s_eurb, s_lab, s_nota, s_lab])
    g.filtro = f"A1:Q{n - 1}"

    # ── Para revisar
    p = L.hoja("Para revisar")
    p.color_pestana = "D97706"
    p.anchos = {1: 5, 2: 26, 3: 11, 4: 12, 5: 52, 6: 52, 7: 30}
    p.fila(1, ["Nº", "Proveedor", "Total", "Estado", "Qué pasa", "Qué hacer", "Norma"], s_cab)
    p.altos[1] = 24
    p.inmovil = (2, 1)
    fi = 2
    orden = {"revisar": 0, "ilegible": 1, "no": 2, "duplicado": 3}
    for d in sorted([d for d in docs if d["estado"] != "listo" or d.get("que_hacer")], key=lambda x: orden.get(x["estado"], 4)):
        p.fila(fi, [d.get("id"), d.get("emisor"), d.get("total"), ESTADOS[d["estado"]][0], d.get("motivo", ""), d.get("que_hacer", ""), d.get("norma", "")],
               [s_txtc, s_txt, s_eur, s_est[d["estado"]], s_txt, s_txt, s_txt])
        fi += 1

    # ── Mensajes ya escritos
    if D.get("mensajes"):
        m = L.hoja("Mensajes")
        m.color_pestana = "059669"
        m.anchos = {1: 26, 2: 34, 3: 90}
        m.fila(1, ["Para", "Asunto", "Mensaje (cópialo y cambia lo que va entre [ ])"], s_cab)
        for j, ms in enumerate(D["mensajes"], start=2):
            m.fila(j, [ms.get("para"), ms.get("asunto"), ms.get("texto")], [s_txt, s_txt, s_txt])
            m.altos[j] = max(45, 15 * (ms.get("texto", "").count("\n") + 2))

    # ── RECIBIDAS_GASTOS (columnas de la plantilla oficial de libros registro de la AEAT)
    a = L.hoja("RECIBIDAS_GASTOS")
    a.color_pestana = "6B7280"
    f1 = {1: "Autoliquidación", 3: "Actividad", 6: "Tipo de Factura", 7: "Concepto de\nGasto", 8: "Gasto Deducible", 9: "Fecha\nExpedición", 10: "Fecha\nOperación",
          11: "Identificación Factura del Expedidor", 13: "Fecha\nRecepción", 14: "Número\nRecepción", 15: "Número\nRecepción Final", 16: "NIF Expedidor",
          19: "Nombre\nExpedidor", 20: "Clave de\nOperación", 21: "Bien de Inversión", 22: "Inversión del Sujeto Pasivo", 23: "Deducible en Periodo Posterior",
          24: "Periodo Deducción", 26: "Total\nFactura", 27: "Base\nImponible", 28: "Tipo\nde IVA", 29: "Cuota IVA\nSoportado", 30: "Cuota Deducible",
          31: "Tipo de\nRecargo Eq.", 32: "Cuota\nRecargo Eq.", 33: "Pago (Operación Criterio de Caja de IVA y/o artículo 7.2.1º de Reglamento del IRPF)",
          37: "Tipo Retención\ndel IRPF", 38: "Importe Retenido\ndel IRPF", 39: "Registro Acuerdo Facturación", 40: "Inmueble", 42: "Referencia Externa"}
    f2 = {1: "Ejercicio", 2: "Periodo", 3: "Código", 4: "Tipo", 5: "Grupo o Epígrafe del IAE", 11: "(Serie-Número)", 12: "Número-Final", 16: "Tipo",
          17: "Código País", 18: "Identificación", 24: "Ejercicio", 25: "Periodo", 33: "Fecha", 34: "Importe", 35: "Medio Utilizado",
          36: "Identificación Medio Utilizado", 40: "Situación", 41: "Referencia Catastral"}
    s_a = E.estilo(negrita=True, fondo="D9E1F2", borde=True, h="center", ajustar=True)
    for c in range(1, 43):
        a.pon(1, c, f1.get(c, ""), s_a)
        a.pon(2, c, f2.get(c, ""), s_a)
        a.anchos[c] = 13
    a.anchos.update({11: 20, 19: 28})
    a.altos[1] = 45
    a.altos[2] = 30
    for c1, c2 in [(1, 2), (3, 5), (11, 12), (16, 18), (24, 25), (33, 36), (40, 41)]:
        a.combina(1, c1, 1, c2)
    trim = D.get("trimestre", "")
    act = tit.get("actividad_aeat", {"codigo": "A", "tipo": "05" if tit.get("tipo") == "profesional" else "03", "epigrafe": tit.get("epigrafe", "")})
    fila = 3
    num = 0
    for d in docs:
        if d["estado"] != "listo":
            continue
        num += 1
        pais = (d.get("pais_emisor") or "ES").upper()
        nif = limpia_nif(d.get("nif_emisor"))
        es_isp = bool(d.get("isp"))
        base = d.get("base") if d.get("base") is not None else (d["isp"]["base"] if es_isp else None)
        tipo = d.get("tipo_iva") if not es_isp else d["isp"].get("tipo", 21)
        cuota = d.get("cuota") if not es_isp else d["isp"].get("cuota")
        fe = fecha_o_txt(d.get("fecha"))
        vals = {1: int(periodo[:4]) if periodo[:4].isdigit() else "", 2: trim, 3: act.get("codigo"), 4: act.get("tipo"), 5: act.get("epigrafe"),
                6: "F1" if d.get("tipo_doc") in ("factura_completa", "factura_extranjera") else "F2", 7: d.get("categoria"), 8: d["gasto_deducible"],
                9: fe, 10: fe, 11: d.get("numero"), 13: fe, 14: str(num), 16: "01" if pais == "ES" else "02", 17: pais,
                18: nif[2:] if pais == "ES" and nif.startswith("ES") else nif, 19: d.get("emisor"), 20: "09" if es_isp and pais in UE else "01",
                21: "N", 22: "S" if es_isp else "N", 23: "N", 26: d.get("total"), 27: base, 28: tipo, 29: cuota, 30: d["iva_deducible"],
                42: d.get("archivo")}
        for c in range(1, 43):
            v = vals.get(c)
            st = s_fec if c in (9, 10, 13) else s_eur if c in (8, 26, 27, 29, 30) else s_txt
            a.pon(fila, c, v, st)
        fila += 1
    a.pon(fila + 1, 1, "Mismas columnas y códigos que la plantilla oficial de libros registro unificados de la AEAT (PLANTILLA_LIBROS_UNIFICADOS.xlsx). Solo los gastos «Listo». Tu gestor puede copiarlas a su plantilla o a su programa.", s_nota)
    a.combina(fila + 1, 1, fila + 1, 19)
    a.altos[fila + 1] = 30
    a.inmovil = (3, 1)

    L.guarda(salida)
    print(f"Excel hecho: {salida}")
    print(f"  {len(docs)} documentos · {len(validos)} listos · {len(pend)} para revisar · {len(fuera)} no entran · {len(dups)} duplicados")
    print(f"  Total pagado {euros(tot_pagado)} · IVA deducible {euros(tot_iva)} · gasto deducible {euros(tot_gasto)}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "revisar":
        revisar(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == "excel":
        excel(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
        sys.exit(2)

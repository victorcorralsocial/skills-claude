#!/usr/bin/env python3
"""Calcula el IRPF de 2026 de cada persona de hogar.json y cuánto baja con cada medida.

Hace las cuentas de verdad (régimen común, tributación individual):
  rendimiento neto del trabajo (Seguridad Social, colegio obligatorio hasta 500 €, sindicato,
  2.000 € de otros gastos, reducción del art. 20), actividades económicas (en estimación directa
  simplificada, el 10 % de gastos de difícil justificación de 2026 con máximo de 3.000 €),
  base del ahorro (compensación de ganancias y pérdidas, el 25 % cruzado y las pérdidas
  pendientes de años anteriores, que caducan a los 4 años), reducción por planes de pensiones
  (1.500 €, el 30 %, el plan de empleo con su tabla y el de autónomos), mínimos personales y
  familiares estatales y de la comunidad, escalas estatal y autonómica, donativos (Ley 49/2002),
  eficiencia energética (DA 50), deducciones autonómicas con límite de renta y la de maternidad.

Después repite el cálculo con cada medida de "medidas" (una a una y todas juntas) y da el ahorro
en euros: la diferencia del impuesto sin y con la medida.

Solo usa la biblioteca estándar. Escribe cuentas.json al lado de hogar.json.
Uso: python3 renta.py hogar.json
El formato está en referencias/formato-datos.md.
"""
import copy
import json
import sys
from pathlib import Path

# ----------------------------------------------------------------- escalas 2026
# Cada tramo: [base desde, cuota acumulada en ese punto, tipo marginal %]
ESTATAL = [[0, 0, 9.5], [12450, 1182.75, 12], [20200, 2112.75, 15], [35200, 4362.75, 18.5],
           [60000, 8950.75, 22.5], [300000, 62950.75, 24.5]]                     # LIRPF art. 63
AHORRO_MITAD = [[0, 0, 9.5], [6000, 570, 10.5], [50000, 5190, 11.5], [200000, 22440, 13.5],
                [300000, 35940, 15]]                                             # arts. 66 y 76

AUTONOMICAS = {  # escala autonómica general de 2026 (BOE consolidado de cada ley; ver referencias/fuentes.md)
    "Andalucía": [[0, 0, 9.5], [13000, 1235, 12], [21100, 2207, 15], [35200, 4322, 18.5], [60000, 8910, 22.5]],
    "Aragón": [[0, 0, 9.5], [13072.5, 1241.89, 12], [21210, 2218.39, 15], [36960, 4580.89, 18.5], [52500, 7455.79, 20.5],
               [60000, 8993.29, 23], [80000, 13593.29, 24], [90000, 15993.29, 25], [130000, 25993.29, 25.5]],
    "Principado de Asturias": [[0, 0, 9], [12450, 1120.5, 12], [17707.2, 1751.36, 14], [33007.2, 3893.36, 19.2],
                               [53407.2, 7810.16, 21.5], [70000, 11377.62, 22.5], [90000, 15877.62, 25], [175000, 37127.62, 26]],
    "Illes Balears": None,  # se rellena abajo
    "Canarias": [[0, 0, 9], [13748, 1237.32, 11.5], [19422, 1889.83, 14], [35924, 4200.11, 18.5], [57566, 8203.88, 23.5],
                 [93268, 16593.85, 25], [123745, 24213.1, 26]],
    "Cantabria": [[0, 0, 8.5], [13000, 1105, 11], [21000, 1985, 14.5], [35200, 4044, 18], [60000, 8508, 22.5], [90000, 15258, 24.5]],
    "Castilla-La Mancha": [[0, 0, 9.5], [12450, 1182.75, 12], [20200, 2112.75, 15], [35200, 4362.75, 18.5], [60000, 8950.75, 22.5]],
    "Castilla y León": [[0, 0, 9], [12450, 1120.5, 12], [20200, 2050.5, 14], [35200, 4150.5, 18.5], [53407.2, 7518.83, 21.5]],
    "Cataluña": [[0, 0, 9.5], [12500, 1187.5, 12.5], [22000, 2375, 16], [33000, 4135, 19], [53000, 7935, 21.5],
                 [90000, 15890, 23.5], [120000, 22940, 24.5], [175000, 36415, 25.5]],
    "Extremadura": None,
    "Galicia": [[0, 0, 9], [12985.35, 1168.68, 11.65], [21068.6, 2110.38, 14.9], [35200, 4215.96, 18.4], [60000, 8779.16, 22.5]],
    "Madrid": [[0, 0, 8.5], [13362.22, 1135.79, 10.7], [19004.63, 1739.53, 12.8], [35425.68, 3841.42, 17.4], [57320.4, 7651.1, 20.5]],
    "Región de Murcia": [[0, 0, 9.5], [12450, 1182.75, 11.2], [20200, 2050.75, 13.3], [34000, 3886.15, 17.9], [60000, 8540.15, 22.5]],
    "La Rioja": [[0, 0, 8], [12450, 996, 10.6], [20200, 1817.5, 13.6], [35200, 3857.5, 17.8], [40000, 4711.9, 18.3],
                 [50000, 6541.9, 19], [60000, 8441.9, 24.5], [120000, 23141.9, 27]],
    "Comunitat Valenciana": [[0, 0, 8.8], [12000, 1056, 11.7], [22000, 2226, 14.6], [32000, 3686, 17], [42000, 5386, 19.4],
                             [52000, 7326, 21.9], [62000, 9516, 24.4], [72000, 11956, 26.1], [100000, 19264, 27.35],
                             [150000, 32939, 28.35], [200000, 47114, 29.35]],
}

ALIAS = {"valencia": "Comunitat Valenciana", "comunidad valenciana": "Comunitat Valenciana", "c. valenciana": "Comunitat Valenciana",
         "comunitat valenciana": "Comunitat Valenciana", "madrid": "Madrid", "comunidad de madrid": "Madrid", "andalucia": "Andalucía",
         "andalucía": "Andalucía", "aragon": "Aragón", "aragón": "Aragón", "asturias": "Principado de Asturias",
         "principado de asturias": "Principado de Asturias", "baleares": "Illes Balears", "illes balears": "Illes Balears",
         "islas baleares": "Illes Balears", "canarias": "Canarias", "cantabria": "Cantabria", "castilla-la mancha": "Castilla-La Mancha",
         "castilla la mancha": "Castilla-La Mancha", "castilla y leon": "Castilla y León", "castilla y león": "Castilla y León",
         "cataluna": "Cataluña", "cataluña": "Cataluña", "catalunya": "Cataluña", "extremadura": "Extremadura", "galicia": "Galicia",
         "murcia": "Región de Murcia", "region de murcia": "Región de Murcia", "región de murcia": "Región de Murcia",
         "la rioja": "La Rioja", "rioja": "La Rioja"}
FORALES = ("navarra", "álava", "alava", "bizkaia", "vizcaya", "gipuzkoa", "guipúzcoa", "pais vasco", "país vasco", "euskadi")

# Mínimos: personal (total hasta 65 / más de 65 / más de 75), descendientes 1.º-4.º, menor de 3, ascendiente (+75), discapacidad (33 %, 65 %, asistencia)
MIN_ESTATAL = {"personal": (5550, 6700, 8100), "desc": (2400, 2700, 4000, 4500), "menor3": 2800, "asc": (1150, 1400),
               "disc": (3000, 9000, 3000)}
MIN_AUTONOMICOS = {
    "Galicia": {"personal": (5789, 6988, 8448), "desc": (2503, 2816, 4172, 4694), "menor3": 2920, "asc": (1199, 1460), "disc": (3129, 9387, 3129)},
    "Andalucía": {"personal": (5790, 6990, 8450), "desc": (2510, 2820, 4170, 4700), "menor3": 2920, "asc": (1200, 1460), "disc": (3130, 9390, 3130)},
    "Principado de Asturias": {"personal": (6105, 7370, 8910), "desc": (2640, 2970, 4400, 4950), "menor3": 3080, "asc": (1265, 1540), "disc": (3300, 9900, 3300)},
    "Comunitat Valenciana": {"personal": (6105, 7370, 8910), "desc": (2640, 2970, 4400, 4950), "menor3": 3080, "asc": (1265, 1540), "disc": (3300, 9900, 3300)},
    "Canarias": {"personal": (5606, 6768, 8182), "desc": (2424, 2727, 4040, 4545), "menor3": 2828, "asc": (1162, 1414), "disc": (3030, 9090, 3030)},
    "Illes Balears": {"personal": (5550, 7370, 8910), "desc": (2400, 2970, 4400, 4950), "menor3": 2800, "asc": (1265, 1540), "disc": (3300, 9900, 3300)},
    "Madrid": {"personal": (5956.65, 7190.91, 8693.49), "desc": (2575.85, 2897.83, 4400, 4950), "menor3": 3005.16, "asc": (1234.26, 1502.58), "disc": (3219.81, 9659.44, 3219.81)},
}


def _escala_extremadura():
    return [[0, 0, 7.75], [12450, 964.88, 9.75], [20200, 1720.5, 16], [24200, 2360.5, 17.5], [35200, 4285.5, 21],
            [60000, 9493.5, 23.5], [80200, 14240.5, 24], [99200, 18800.5, 24.5], [120200, 23945.5, 25]]


def _escala_baleares():
    return [[0, 0, 9], [10000, 900, 11.25], [18000, 1800, 14.25], [30000, 3510, 17.5], [48000, 6660, 19], [70000, 10840, 21.75],
            [90000, 15190, 22.75], [120000, 22015, 23.75], [175000, 35077.5, 24.75]]


AUTONOMICAS["Extremadura"] = _escala_extremadura()
AUTONOMICAS["Illes Balears"] = _escala_baleares()


def escala(tabla, base):
    base = max(0.0, base)
    tramo = tabla[0]
    for t in tabla:
        if base >= t[0]:
            tramo = t
    return tramo[1] + (base - tramo[0]) * tramo[2] / 100


def marginal(tabla, base):
    base = max(0.0, base)
    tipo = tabla[0][2]
    for t in tabla:
        if base >= t[0]:
            tipo = t[2]
    return tipo


def n(x):
    try:
        return float(x or 0)
    except (TypeError, ValueError):
        return 0.0


def comunidad_de(p):
    c = (p.get("comunidad") or "").strip()
    if c.lower() in FORALES:
        raise SystemExit(f"{c} tiene su propio IRPF (régimen foral): este script solo hace el régimen común.")
    c = ALIAS.get(c.lower(), c)
    if c not in AUTONOMICAS:
        raise SystemExit(f"No conozco la comunidad «{p.get('comunidad')}». Usa una de: {', '.join(AUTONOMICAS)}")
    return c


def minimos(p, tabla):
    edad = n(p.get("edad"))
    personal = tabla["personal"][2 if edad > 75 else 1 if edad > 65 else 0]
    total = personal
    hijos = sorted(p.get("descendientes") or [], key=lambda d: -n(d.get("edad")))
    for i, d in enumerate(hijos):
        parte = 0.5 if d.get("compartido", True) else 1.0
        cantidad = tabla["desc"][min(i, 3)]
        if n(d.get("edad")) < 3:
            cantidad += tabla["menor3"]
        total += cantidad * parte
    for a in p.get("ascendientes") or []:
        parte = n(a.get("parte") or 1)
        total += (tabla["asc"][0] + (tabla["asc"][1] if n(a.get("edad")) > 75 else 0)) * parte
    disc = n(p.get("discapacidad"))
    if disc >= 65:
        total += tabla["disc"][1]
    elif disc >= 33:
        total += tabla["disc"][0]
    return round(total, 2)


def tope_empleo(e):
    """Lo máximo que el trabajador puede aportar al plan de empleo y que sube el límite (art. 52.1.b.1.º)."""
    if e <= 0:
        return 0.0
    if e <= 500:
        return 2.5 * e
    if e <= 1500:
        return 1250 + 0.25 * (e - 500)
    return e


def calcula(p):
    com = comunidad_de(p)
    r = {"comunidad": com}
    # --- trabajo
    t = p.get("trabajo") or {}
    rit = n(t.get("bruto")) + n((p.get("prevision") or {}).get("empleo_empresa"))
    gastos_ae = n(t.get("seguridad_social")) + min(n(t.get("colegio")), 500) + n(t.get("sindicato")) + min(n(t.get("defensa_juridica")), 300)
    otros = min(2000.0, max(0.0, rit - gastos_ae)) if rit > 0 else 0.0
    otras_rentas = n((p.get("actividad") or {}).get("rendimiento_neto")) + n((p.get("ahorro") or {}).get("intereses_dividendos")) + n((p.get("ahorro") or {}).get("ganancias"))
    rn_previo = rit - gastos_ae
    red20 = 0.0
    if rit > 0 and rn_previo < 19747.5 and otras_rentas <= 6500:
        if rn_previo <= 14852:
            red20 = 7302
        elif rn_previo <= 17673.52:
            red20 = 7302 - 1.75 * (rn_previo - 14852)
        else:
            red20 = 2364.34 - 1.14 * (rn_previo - 17673.52)
    rnt = max(0.0, rit - gastos_ae - otros - red20)
    r.update(rendimiento_integro_trabajo=round(rit, 2), gastos_trabajo=round(gastos_ae + otros, 2), reduccion_art20=round(red20, 2),
             rendimiento_neto_trabajo=round(rnt, 2))
    # --- actividad económica
    a = p.get("actividad") or {}
    rna = n(a.get("rendimiento_neto"))
    dificil = 0.0
    if a.get("simplificada") and rna > 0:
        dificil = min(0.10 * rna, 3000.0)  # DA 67 LIRPF: 5 % + 5 puntos en 2026, máx. 3.000 €
    rna -= dificil
    r.update(gastos_dificil_justificacion=round(dificil, 2), rendimiento_neto_actividad=round(rna, 2))
    big = rnt + rna + n(p.get("otras_rentas_generales"))
    # --- ahorro
    s = p.get("ahorro") or {}
    rcm = n(s.get("intereses_dividendos"))
    gp = n(s.get("ganancias")) - n(s.get("perdidas"))
    cupo_rcm = 0.25 * max(rcm, 0)
    cupo_gp = 0.25 * max(gp, 0)
    nuevas_pend_gp = 0.0
    if gp < 0:
        x = min(-gp, cupo_rcm)
        rcm -= x
        gp += x
        cupo_rcm -= x
        nuevas_pend_gp = -gp
        gp = 0.0
    if rcm < 0:
        x = min(-rcm, cupo_gp)
        gp -= x
        rcm += x
        rcm = min(rcm, 0)
    pend = sorted([dict(x) for x in s.get("perdidas_pendientes") or []], key=lambda x: n(x.get("año")))
    usadas, caducan = [], []
    for x in pend:
        año, imp = int(n(x.get("año"))), n(x.get("importe"))
        if año < 2022:
            continue  # ya caducadas: 4 años siguientes
        use = min(imp, gp)
        gp -= use
        resto = imp - use
        use2 = min(resto, cupo_rcm, max(rcm, 0))
        rcm -= use2
        cupo_rcm -= use2
        resto -= use2
        usadas.append({"año": año, "usado": round(use + use2, 2)})
        if año == 2022 and resto > 0:
            caducan.append({"año": año, "importe": round(resto, 2)})
    bia = max(rcm, 0) + max(gp, 0)
    r.update(base_imponible_general=round(big, 2), base_imponible_ahorro=round(bia, 2),
             perdidas_pendientes_usadas=usadas, perdidas_que_caducan=caducan, perdidas_nuevas_pendientes=round(nuevas_pend_gp, 2))
    # --- reducción por previsión social (arts. 51-52)
    pv = p.get("prevision") or {}
    ind, emp_e, emp_t, aut = n(pv.get("individual")), n(pv.get("empleo_empresa")), n(pv.get("empleo_trabajador")), n(pv.get("autonomos_ppes"))
    inc = min(min(emp_e + min(emp_t, tope_empleo(emp_e)), 8500) + min(aut, 4250), 8500)
    limite = min(0.30 * max(rnt + rna, 0), 1500 + inc)
    aport = ind + emp_e + emp_t + aut
    red_prev = min(aport, limite, max(big, 0))
    conyuge = min(n(pv.get("conyuge")), 1000) if pv.get("conyuge_gana_menos_de_8000") else 0.0
    red_prev_total = min(red_prev + conyuge, max(big, 0))
    blg = max(0.0, big - red_prev_total)
    bla = bia
    r.update(aportaciones_prevision=round(aport, 2), limite_prevision=round(limite, 2), reduccion_prevision=round(red_prev_total, 2),
             aportacion_sin_reducir=round(max(0, aport - red_prev), 2),
             base_liquidable_general=round(blg, 2), base_liquidable_ahorro=round(bla, 2))
    # --- mínimos y cuotas
    me = minimos(p, MIN_ESTATAL)
    ma = minimos(p, MIN_AUTONOMICOS.get(com, MIN_ESTATAL))
    esc_a = AUTONOMICAS[com]
    cie = escala(ESTATAL, blg) - escala(ESTATAL, min(blg, me))
    cia = escala(esc_a, blg) - escala(esc_a, min(blg, ma))
    rem_e, rem_a = max(0.0, me - blg), max(0.0, ma - blg)
    cie += escala(AHORRO_MITAD, bla) - escala(AHORRO_MITAD, min(bla, rem_e))
    cia += escala(AHORRO_MITAD, bla) - escala(AHORRO_MITAD, min(bla, rem_a))
    r.update(minimo_estatal=me, minimo_autonomico=ma, cuota_integra_estatal=round(cie, 2), cuota_integra_autonomica=round(cia, 2),
             tipo_marginal_general=round(marginal(ESTATAL, blg) + marginal(esc_a, blg), 2),
             tipo_marginal_ahorro=round(2 * marginal(AHORRO_MITAD, bla), 2))
    # --- deducciones
    d = p.get("deducciones") or {}
    don = n(d.get("donativos"))
    base_don = min(don, 0.10 * (blg + bla))
    ded_don = 0.8 * min(base_don, 250) + (0.45 if d.get("donativos_recurrentes") else 0.40) * max(0, base_don - 250)
    efi = 0.20 * min(n(d.get("eficiencia_20")), 5000) + 0.40 * min(n(d.get("eficiencia_40")), 7500) + 0.60 * min(n(d.get("eficiencia_60")), 5000)
    otras_estatales = n(d.get("otras_estatales"))
    renta = blg + bla
    auton, lista_aut = 0.0, []
    for x in d.get("autonomicas") or []:
        bruto = n(x.get("importe_fijo")) if x.get("importe_fijo") is not None else n(x.get("porcentaje")) / 100 * n(x.get("gasto"))
        tope = n(x.get("maximo")) if x.get("maximo") is not None else None
        factor = 1.0
        rmax, rplena = x.get("renta_maxima"), x.get("renta_completa")
        if rmax is not None and renta > n(rmax):
            factor = 0.0
        elif rplena is not None and rmax is not None and renta > n(rplena):
            factor = 1 - (renta - n(rplena)) / (n(rmax) - n(rplena))
        if tope is not None:
            valor = min(bruto, tope * factor)
        else:
            valor = bruto * factor
        valor = max(0.0, valor)
        auton += valor
        lista_aut.append({"nombre": x.get("nombre"), "importe": round(valor, 2), "factor_renta": round(factor, 3)})
    cle = max(0.0, cie - ded_don / 2 - efi - otras_estatales)
    cla = max(0.0, cia - ded_don / 2 - auton)
    cl = cle + cla
    # --- maternidad (cuota diferencial) y resultado
    m = p.get("maternidad") or {}
    hijos3 = int(n(m.get("hijos_menores_3")))
    mat = 1200 * hijos3 + min(n(m.get("guarderia")), 1000 * hijos3)
    pagado = n(p.get("retenciones")) + n(p.get("pagos_fraccionados"))
    r.update(deduccion_donativos=round(ded_don, 2), deduccion_eficiencia=round(efi, 2), deducciones_autonomicas=lista_aut,
             cuota_liquida_estatal=round(cle, 2), cuota_liquida_autonomica=round(cla, 2), impuesto=round(cl, 2),
             maternidad=round(mat, 2), retenciones_y_pagos=round(pagado, 2), resultado=round(cl - pagado - mat, 2))
    return r


def aplica(hogar, medida):
    h = copy.deepcopy(hogar)
    p = next((x for x in h["personas"] if x.get("id") == medida.get("persona")), None)
    if p is None:
        raise SystemExit(f"La medida «{medida.get('id')}» habla de una persona que no está: {medida.get('persona')}")
    for ruta, valor in (medida.get("cambios") or {}).items():
        partes = ruta.split(".")
        obj = p
        for k in partes[:-1]:
            obj = obj.setdefault(k, {})
        k = partes[-1]
        if isinstance(valor, (int, float)) and not isinstance(valor, bool):
            obj[k] = n(obj.get(k)) + valor
        elif isinstance(valor, list):
            obj[k] = (obj.get(k) or []) + valor
        else:
            obj[k] = valor
    for x in medida.get("cambiar_autonomica") or []:  # {"nombre": "...", "gasto": +100}
        for y in (p.setdefault("deducciones", {}).setdefault("autonomicas", [])):
            if y.get("nombre") == x.get("nombre"):
                for kk, vv in x.items():
                    if kk != "nombre":
                        y[kk] = n(y.get(kk)) + vv if isinstance(vv, (int, float)) else vv
    return h


def todos(hogar):
    return {p["id"]: calcula(p) for p in hogar["personas"]}


def total(res):
    return round(sum(r["impuesto"] for r in res.values()), 2)


def caducadas(res):
    return round(sum(c["importe"] for r in res.values() for c in r["perdidas_que_caducan"]), 2)


def eur(x):
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{s} €"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    ruta = Path(sys.argv[1])
    hogar = json.loads(ruta.read_text(encoding="utf-8"))
    base = todos(hogar)
    salida = {"sin_medidas": base, "impuesto_total_sin_medidas": total(base), "medidas": []}
    print(f"IRPF 2026 estimado, sin hacer nada: {eur(total(base))}")
    for pid, r in base.items():
        signo = "a pagar" if r["resultado"] > 0 else "a devolver"
        print(f"  · {pid} ({r['comunidad']}): base liquidable general {eur(r['base_liquidable_general'])}, ahorro {eur(r['base_liquidable_ahorro'])}, "
              f"tipo marginal {r['tipo_marginal_general']:g} %, impuesto {eur(r['impuesto'])}, resultado {eur(abs(r['resultado']))} {signo}")
        for c in r["perdidas_que_caducan"]:
            print(f"    ⚠️ {eur(c['importe'])} de pérdidas de {c['año']} caducan sin usar si no hace nada")
    for m in hogar.get("medidas") or []:
        res = todos(aplica(hogar, m))
        ahorro = round(total(base) - total(res), 2)
        futuro = 0.0
        dif_cad = caducadas(base) - caducadas(res)
        if dif_cad > 0:
            futuro = round(dif_cad * 0.19, 2)  # lo que costaría esa ganancia en el futuro al 19 % (primer tramo del ahorro)
        item = {"id": m.get("id"), "persona": m.get("persona"), "que": m.get("que"), "tipo": m.get("tipo"),
                "ahorro": ahorro, "ahorro_futuro": futuro, "impuesto_con_medida": total(res),
                "detalle": {k: {"impuesto": v["impuesto"], "resultado": v["resultado"], "base_liquidable_general": v["base_liquidable_general"],
                                "tipo_marginal_general": v["tipo_marginal_general"]} for k, v in res.items()}}
        salida["medidas"].append(item)
        extra = f" (y {eur(futuro)} en el futuro: pérdidas que ya no caducan)" if futuro else ""
        print(f"- {m.get('id')}: {m.get('que')} → baja {eur(ahorro)}{extra} [{m.get('tipo')}]")
    for etiqueta, filtro in (("seguro", ("seguro",)), ("todo", ("seguro", "posible"))):
        ms = [m for m in hogar.get("medidas") or [] if m.get("tipo") in filtro and not m.get("fuera_del_total")]
        h = hogar
        for m in ms:
            h = aplica(h, m)
        res = todos(h)
        salida[f"con_medidas_{etiqueta}"] = res
        salida[f"ahorro_{etiqueta}"] = round(total(base) - total(res), 2)
        salida[f"ahorro_futuro_{etiqueta}"] = round((caducadas(base) - caducadas(res)) * 0.19, 2)
        print(f"Todas las medidas «{etiqueta}» juntas: el impuesto pasa de {eur(total(base))} a {eur(total(res))} → {eur(total(base) - total(res))} menos")
        for pid, r in res.items():
            signo = "a pagar" if r["resultado"] > 0 else "a devolver"
            print(f"  · {pid}: resultado {eur(abs(r['resultado']))} {signo} (antes {eur(abs(base[pid]['resultado']))} {'a pagar' if base[pid]['resultado'] > 0 else 'a devolver'})")
    salida["ahorro_por_cuando"] = {}
    for cuando in sorted({m.get("cuando", "antes del 31-12") for m in hogar.get("medidas") or []}):
        for etiqueta, filtro in (("seguro", ("seguro",)), ("todo", ("seguro", "posible"))):
            ms = [m for m in hogar.get("medidas") or [] if m.get("cuando", "antes del 31-12") == cuando
                  and m.get("tipo") in filtro and not m.get("fuera_del_total")]
            h = hogar
            for m in ms:
                h = aplica(h, m)
            res = todos(h)
            salida["ahorro_por_cuando"].setdefault(cuando, {})[etiqueta] = round(total(base) - total(res), 2)
        print(f"Solo «{cuando}»: {eur(salida['ahorro_por_cuando'][cuando]['seguro'])} seguro · {eur(salida['ahorro_por_cuando'][cuando]['todo'])} con lo posible")
    out = ruta.with_name("cuentas.json")
    out.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Detalle en {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Comprueba las cuentas de un presupuesto de obra y calcula lo que cambia con el IVA. Sin dependencias.

Uso:
  python3 cuentas.py partidas.json
partidas.json (lo escribe Claude con la herramienta de escribir):
  {"partidas": [{"cod": "1.01", "desc": "…", "ud": "m²", "med": 26.5, "precio": 14.5, "importe": 384.25}],
   "porcentajes": [{"concepto": "Medios auxiliares", "pct": 3}],
   "base": 15540.38, "iva_pct": 21, "iva": 3263.48, "total": 18803.86, "adelanto_pct": 50}
Salida: JSON por pantalla (errores de cuentas, totales recalculados, total con IVA del 10 % y del 21 %,
adelanto en euros y límite legal de pago en efectivo).
"""
import json
import sys

LIMITE_EFECTIVO = 1000  # Ley 7/2012, art. 7.1 (redacción de la Ley 11/2021): pagos con empresario o profesional


def r2(x):
    return round(float(x) + 1e-9, 2)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    partidas = d.get("partidas", [])
    errores, suma = [], 0.0
    for p in partidas:
        imp = float(p.get("importe") or 0)
        suma += imp
        if p.get("med") not in (None, "") and p.get("precio") not in (None, ""):
            calc = r2(float(p["med"]) * float(p["precio"]))
            if abs(calc - imp) > 1:
                errores.append({"partida": p.get("cod"), "dice": imp, "medicion_x_precio": calc, "diferencia": r2(imp - calc)})
    suma = r2(suma)
    recargos = [{"concepto": x.get("concepto"), "pct": x.get("pct"), "importe": r2(suma * float(x.get("pct") or 0) / 100)}
                for x in d.get("porcentajes", [])]
    base_calc = r2(suma + sum(x["importe"] for x in recargos))
    base = float(d.get("base") or base_calc)
    if d.get("base") and abs(base - base_calc) > 1:
        errores.append({"concepto": "base imponible", "dice": base, "calculada": base_calc, "diferencia": r2(base - base_calc)})
    iva_pct = float(d.get("iva_pct") or 0)
    iva_calc = r2(base * iva_pct / 100)
    if d.get("iva") and abs(float(d["iva"]) - iva_calc) > 1:
        errores.append({"concepto": "IVA", "dice": d["iva"], "calculado": iva_calc})
    total_calc = r2(base + iva_calc)
    if d.get("total") and abs(float(d["total"]) - total_calc) > 1:
        errores.append({"concepto": "total", "dice": d["total"], "calculado": total_calc})
    total = float(d.get("total") or total_calc)
    con10, con21 = r2(base * 1.10), r2(base * 1.21)
    ad = float(d.get("adelanto_pct") or 0)
    r = {
        "partidas": len(partidas),
        "suma_partidas": suma,
        "recargos": recargos,
        "base_imponible": r2(base),
        "iva_aplicado_pct": iva_pct,
        "total_pedido": r2(total),
        "cuentas_cuadran": not errores,
        "errores": errores,
        "total_con_iva_10": con10,
        "total_con_iva_21": con21,
        "diferencia_iva_21_frente_a_10": r2(con21 - con10),
        "adelanto_pct": ad,
        "adelanto_eur": r2(total * ad / 100),
        "limite_pago_efectivo_eur": LIMITE_EFECTIVO,
        "materiales_max_para_iva_10": r2(base * 0.40),
        "partidas_alzadas": [p.get("cod") for p in partidas if str(p.get("ud", "")).strip().upper() in ("PA", "P.A.", "PARTIDA ALZADA")],
        "mayores_importes": [{"cod": p.get("cod"), "importe": p.get("importe"), "pct_del_total": r2(float(p.get("importe") or 0) / suma * 100) if suma else None}
                             for p in sorted(partidas, key=lambda p: -float(p.get("importe") or 0))[:5]],
    }
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

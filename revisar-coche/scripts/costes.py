#!/usr/bin/env python3
"""Cuentas de la compra de un coche de segunda mano en España. Sin dependencias.

Uso:
  python3 costes.py itp --valor-tabla 21500 --matriculacion 2018-06 --tipo 4 [--fecha 2026-12-02]
      Base del ITP (compra a un particular) = valor de la tabla de Hacienda × % por años de uso
      (tabla de depreciación de la Orden de precios medios de venta, la misma desde 1998) × tipo de la comunidad.
  python3 costes.py financiacion --contado 17850 --cuota 307.95 --meses 84 [--entrada 0] [--comision 705.08] [--financiado 17850]
      Lo que pagas en total financiando y cuánto más que al contado.
  python3 costes.py umbral --contado 16500 --financiado 13250 --meses 72 [--comision-pct 3]
      Si el anuncio pide menos financiando y no da el interés: a partir de qué TIN financiar sale más caro que el contado.
Salida: JSON por pantalla.
"""
import argparse
import json
from datetime import date

# Años de uso → % del valor de la tabla (Anexo de la Orden HAC/1501/2025, igual que desde la Orden de 15-12-1998)
TABLA = [(1, 100), (2, 84), (3, 67), (4, 56), (5, 47), (6, 39), (7, 34), (8, 28), (9, 24), (10, 19), (11, 17), (12, 13)]


def porcentaje(anios):
    for hasta, pct in TABLA:
        if anios <= hasta:
            return pct
    return 10


def itp(a):
    y, m = (int(x) for x in a.matriculacion.split("-")[:2])
    hoy = date.fromisoformat(a.fecha) if a.fecha else date.today()
    meses = (hoy.year - y) * 12 + (hoy.month - m)
    anios = meses / 12
    pct = porcentaje(anios)
    base = a.valor_tabla * pct / 100
    return {"anios_de_uso": round(anios, 1), "porcentaje_tabla": pct, "base": round(base, 2),
            "tipo_pct": a.tipo, "itp": round(base * a.tipo / 100, 2),
            "nota": "Solo si vende un particular. Si vende un profesional, la venta lleva IVA y no se paga ITP. "
                    "Si el precio de compra es mayor que la base, Hacienda toma el precio."}


def financiacion(a):
    total = a.cuota * a.meses + a.entrada
    con_comision = total + a.comision
    return {"contado": a.contado, "precio_financiado": a.financiado or a.contado, "entrada": a.entrada,
            "cuotas": round(a.cuota * a.meses, 2), "total_pagado": round(total, 2),
            "total_con_comision": round(con_comision, 2),
            "sobrecoste": round(total - a.contado, 2), "sobrecoste_con_comision": round(con_comision - a.contado, 2),
            "nota": "La comisión de apertura a veces va dentro de las cuotas: mira las condiciones legales del anuncio."}


def es(n, dec=0):
    return f"{n:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def cuota(capital, tin, meses):
    i = tin / 100 / 12
    return capital * i / (1 - (1 + i) ** -meses) if i else capital / meses


def umbral(a):
    capital = a.financiado * (1 + a.comision_pct / 100)
    lo, hi = 0.0, 40.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if cuota(capital, mid, a.meses) * a.meses > a.contado:
            hi = mid
        else:
            lo = mid
    ejemplos = {f"TIN {t} %": {"cuota": round(cuota(capital, t, a.meses), 2), "total": round(cuota(capital, t, a.meses) * a.meses, 2),
                               "frente_al_contado": round(cuota(capital, t, a.meses) * a.meses - a.contado, 2)}
                for t in (5, 7, 9, 11)}
    return {"contado": a.contado, "precio_financiado": a.financiado, "meses": a.meses, "comision_pct": a.comision_pct,
            "descuento_por_financiar": round(a.contado - a.financiado, 2), "tin_umbral_pct": round(lo, 2),
            "lectura": f"Con un TIN por encima del {es(lo, 1)} % a {a.meses} meses, financiar sale más caro que pagar {es(a.contado)} € al contado.",
            "ejemplos": ejemplos}


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest="que", required=True)
p1 = sub.add_parser("itp")
p1.add_argument("--valor-tabla", type=float, required=True)
p1.add_argument("--matriculacion", required=True, help="AAAA-MM")
p1.add_argument("--tipo", type=float, required=True, help="tipo del ITP de la comunidad en %%")
p1.add_argument("--fecha", default="", help="fecha de la compra AAAA-MM-DD (por defecto, hoy)")
p2 = sub.add_parser("financiacion")
p2.add_argument("--contado", type=float, required=True)
p2.add_argument("--cuota", type=float, required=True)
p2.add_argument("--meses", type=int, required=True)
p2.add_argument("--entrada", type=float, default=0)
p2.add_argument("--comision", type=float, default=0)
p2.add_argument("--financiado", type=float, default=0)
p3 = sub.add_parser("umbral")
p3.add_argument("--contado", type=float, required=True)
p3.add_argument("--financiado", type=float, required=True)
p3.add_argument("--meses", type=int, required=True)
p3.add_argument("--comision-pct", type=float, default=0)
a = ap.parse_args()
print(json.dumps({"itp": itp, "financiacion": financiacion, "umbral": umbral}[a.que](a), ensure_ascii=False, indent=2))

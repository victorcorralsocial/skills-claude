#!/usr/bin/env python3
"""Cuota de una hipoteca (sistema francés) y, si se da el alquiler, la rentabilidad. Sin dependencias.

Uso:
  python3 cuota.py --precio 274900 --tipo 3.1 [--financia 80] [--anios 30] [--gastos 37000]
                   [--alquiler 1100] [--gastos-anuales 2600]
Salida: JSON por pantalla.
"""
import argparse, json

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--precio", type=float, required=True)
ap.add_argument("--tipo", type=float, required=True, help="interés anual en %% (p. ej. 3.1)")
ap.add_argument("--financia", type=float, default=80, help="%% del precio que presta el banco")
ap.add_argument("--anios", type=int, default=30)
ap.add_argument("--gastos", type=float, default=0, help="gastos de compra (ITP, notaría…) en €")
ap.add_argument("--alquiler", type=float, default=0, help="alquiler mensual estimado en €")
ap.add_argument("--gastos-anuales", type=float, default=0, help="IBI, comunidad, seguro, vacío, mantenimiento (€/año)")
a = ap.parse_args()

prestamo = a.precio * a.financia / 100
i, n = a.tipo / 100 / 12, a.anios * 12
cuota = prestamo * i / (1 - (1 + i) ** -n) if i else prestamo / n
r = {"prestamo": round(prestamo), "anios": a.anios, "tipo_pct": a.tipo, "cuota_mes": round(cuota),
     "ahorro_necesario": round(a.precio - prestamo + a.gastos),
     "intereses_totales": round(cuota * n - prestamo)}
if a.alquiler:
    neto = a.alquiler * 12 - a.gastos_anuales
    inversion = a.precio + a.gastos
    r.update({"rentabilidad_bruta_pct": round(a.alquiler * 12 / a.precio * 100, 1),
              "rentabilidad_neta_pct": round(neto / inversion * 100, 1),
              "anios_recuperar": round(inversion / neto, 1) if neto > 0 else None})
print(json.dumps(r, ensure_ascii=False, indent=2))

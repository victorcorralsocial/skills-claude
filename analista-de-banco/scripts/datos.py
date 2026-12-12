#!/usr/bin/env python3
"""Baja los datos públicos de una acción (cotización e informes anuales) a un JSON, sin claves ni instalar nada.

Uso: python3 datos.py TICKER [carpeta_salida]
  TICKER con el sufijo de su bolsa: ITX.MC (Madrid), SAN.MC, IBE.MC, ASML.AS (Ámsterdam), MC.PA (París),
  SAP.DE (Fráncfort), AAPL (EE. UU.)…  Escribe empresa-TICKER.json en la carpeta y enseña un resumen.

Fuente: Yahoo Finance (cotización y series de los informes anuales y trimestrales). Es una fuente pública
pero no oficial: la skill contrasta las cifras clave con la web de la empresa o una segunda fuente.
"""
import json, math, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0"}  # con un navegador completo, Yahoo responde 429

CAMPOS = [
    "TotalRevenue", "GrossProfit", "OperatingIncome", "EBIT", "EBITDA", "NetIncomeCommonStockholders",
    "DilutedEPS", "FreeCashFlow", "OperatingCashFlow", "CapitalExpenditure", "CashDividendsPaid",
    "RepurchaseOfCapitalStock", "ReconciledDepreciation", "InterestExpense", "ResearchAndDevelopment",
    "TotalDebt", "NetDebt", "CashCashEquivalentsAndShortTermInvestments", "StockholdersEquity",
    "TotalAssets", "CurrentAssets", "CurrentLiabilities", "TotalLiabilitiesNetMinorityInterest",
    "OrdinarySharesNumber", "DilutedAverageShares", "InvestedCapital", "TangibleBookValue", "TaxRateForCalcs",
]
TTM = ["TotalRevenue", "NetIncomeCommonStockholders", "FreeCashFlow", "OperatingIncome", "EBITDA", "OperatingCashFlow", "DilutedEPS"]
TRIM = ["TotalRevenue", "NetIncomeCommonStockholders", "OperatingIncome", "GrossProfit", "DilutedEPS"]


def leer(url, intentos=3):
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # red caída o límite: reintenta
            err = e
            time.sleep(2 * (i + 1))
    raise SystemExit(f"No he podido leer {url.split('?')[0]}: {err}")


def series(ticker):
    tipos = [f"annual{c}" for c in CAMPOS] + [f"trailing{c}" for c in TTM] + [f"quarterly{c}" for c in TRIM]
    url = ("https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/"
           f"{urllib.parse.quote(ticker)}?type={','.join(tipos)}&period1=1420070400&period2={int(time.time()) + 86400}")
    res = leer(url).get("timeseries", {}).get("result") or []
    anual, ttm, trim, moneda = {}, {}, {}, None
    for r in res:
        k = r["meta"]["type"][0]
        vals = [x for x in (r.get(k) or []) if x and x.get("reportedValue")]
        if not vals:
            continue
        moneda = moneda or vals[-1].get("currencyCode")
        puntos = [{"fecha": x["asOfDate"], "valor": x["reportedValue"]["raw"]} for x in vals]
        for pre, dest in (("annual", anual), ("trailing", ttm), ("quarterly", trim)):
            if k.startswith(pre):
                dest[k[len(pre):]] = puntos
    return anual, ttm, trim, moneda


def cotizacion(ticker):
    base = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ticker)}"
    sem = leer(base + "?range=5y&interval=1wk&events=div")["chart"]
    if sem.get("error") or not sem.get("result"):
        raise SystemExit(f"Yahoo no conoce el ticker {ticker}: {sem.get('error')}. Prueba con el sufijo de su bolsa (.MC, .PA, .AS, .DE…).")
    r = sem["result"][0]
    meta = r["meta"]
    ts = r.get("timestamp") or []
    cierres = r["indicators"]["quote"][0].get("close") or []
    puntos = [(t, c) for t, c in zip(ts, cierres) if c]
    divs = sorted((r.get("events", {}) or {}).get("dividends", {}).values(), key=lambda d: d["date"])
    return meta, puntos, divs


def estad(puntos, precio, ahora):
    out = {}
    if len(puntos) < 10:
        return out
    def hace(anos):
        lim = ahora - anos * 365.25 * 86400
        cand = [c for t, c in puntos if t <= lim]
        return cand[-1] if cand else None
    for anos in (1, 3, 5):
        p0 = hace(anos)
        if p0:
            tot = precio / p0 - 1
            out[f"rentabilidad_{anos}a_pct"] = round(tot * 100, 1)
            if anos > 1:
                out[f"rentabilidad_{anos}a_anual_pct"] = round(((precio / p0) ** (1 / anos) - 1) * 100, 1)
    ultimos = [c for t, c in puntos if t >= ahora - 365.25 * 86400]
    rets = [math.log(b / a) for a, b in zip(ultimos, ultimos[1:]) if a and b]
    if len(rets) > 10:
        m = sum(rets) / len(rets)
        out["volatilidad_anual_pct"] = round(math.sqrt(sum((x - m) ** 2 for x in rets) / (len(rets) - 1)) * math.sqrt(52) * 100, 1)
    pico, peor, f_pico, f_suelo, f_pico_peor = puntos[0][1], 0, puntos[0][0], None, None
    for t, c in puntos:
        if c > pico:
            pico, f_pico = c, t
        caida = c / pico - 1
        if caida < peor:
            peor, f_suelo, f_pico_peor = caida, t, f_pico
    out["peor_caida_5a_pct"] = round(peor * 100, 1)
    if f_suelo:
        d = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%d-%m-%Y")
        out["peor_caida_5a_desde_hasta"] = f"{d(f_pico_peor)} → {d(f_suelo)}"
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    ticker = sys.argv[1].strip().upper()
    sal = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    sal.mkdir(parents=True, exist_ok=True)
    meta, puntos, divs = cotizacion(ticker)
    anual, ttm, trim, moneda_inf = series(ticker)
    precio = meta.get("regularMarketPrice")
    t_precio = meta.get("regularMarketTime") or time.time()
    ahora = time.time()
    acciones = (anual.get("OrdinarySharesNumber") or [{}])[-1].get("valor")
    div12 = sum(d["amount"] for d in divs if d["date"] >= ahora - 365.25 * 86400)
    datos = {
        "ticker": ticker,
        "nombre": meta.get("longName") or meta.get("shortName"),
        "bolsa": meta.get("fullExchangeName") or meta.get("exchangeName"),
        "moneda_cotizacion": meta.get("currency"),
        "moneda_informes": moneda_inf,
        "precio": precio,
        "fecha_precio": datetime.fromtimestamp(t_precio, timezone.utc).astimezone().strftime("%d-%m-%Y %H:%M"),
        "max_52_semanas": meta.get("fiftyTwoWeekHigh"),
        "min_52_semanas": meta.get("fiftyTwoWeekLow"),
        "acciones": acciones,
        "capitalizacion": round(precio * acciones) if precio and acciones else None,
        "dividendo_12m_por_accion": round(div12, 4) if divs else None,
        "dividendos": [{"fecha": datetime.fromtimestamp(d["date"], timezone.utc).strftime("%d-%m-%Y"), "importe": d["amount"]} for d in divs][-12:],
        "cotizacion_5a": estad(puntos, precio, ahora) if precio else {},
        "anual": anual,
        "ttm": ttm,
        "trimestres": trim,
        "fuente": {
            "nombre": "Yahoo Finance (cotización y series de los informes; fuente pública, no oficial)",
            "enlace": f"https://finance.yahoo.com/quote/{urllib.parse.quote(ticker)}/",
            "descargado": datetime.now().strftime("%d-%m-%Y %H:%M"),
        },
        "avisos": [],
    }
    if moneda_inf and meta.get("currency") and moneda_inf != meta.get("currency"):
        datos["avisos"].append(f"La acción cotiza en {meta.get('currency')} y los informes están en {moneda_inf}: convierte antes de comparar precio y beneficios.")
    if not anual.get("NetIncomeCommonStockholders"):
        datos["avisos"].append("Sin beneficio anual en la fuente: búscalo en el último informe de la empresa.")
    if not anual.get("CurrentAssets"):
        datos["avisos"].append("Sin activo corriente: normal en bancos y aseguradoras (su balance no se lee igual).")
    ultimo = max((v[-1]["fecha"] for v in anual.values() if v), default=None)
    datos["ultimo_ejercicio"] = ultimo
    nombre = sal / f"empresa-{ticker.replace('/', '_')}.json"
    nombre.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")

    def m(x):
        return "—" if x is None else f"{x / 1e6:,.0f} M".replace(",", ".")
    ni = (anual.get("NetIncomeCommonStockholders") or [{}])[-1].get("valor")
    ven = (anual.get("TotalRevenue") or [{}])[-1].get("valor")
    print(f"{datos['nombre']} ({ticker}, {datos['bolsa']})")
    print(f"  Precio: {precio} {datos['moneda_cotizacion']} el {datos['fecha_precio']} · 52 semanas: {datos['min_52_semanas']}-{datos['max_52_semanas']}")
    print(f"  Capitalización: {m(datos['capitalizacion'])} {datos['moneda_cotizacion']} · último ejercicio: {ultimo}")
    print(f"  Ventas: {m(ven)} · beneficio: {m(ni)} ({moneda_inf}) · campos anuales: {len(anual)} · trimestres: {len(trim)}")
    for a in datos["avisos"]:
        print("  ⚠️ ", a)
    print(f"  → {nombre}")


if __name__ == "__main__":
    main()

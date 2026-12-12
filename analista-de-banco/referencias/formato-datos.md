# Formatos de los archivos

## `valoracion-TICKER.json` (lo escribe el analista de valoración; lo lee `dcf.py`)
Cifras en **millones** de la moneda de los informes, salvo el precio (por acción, en la moneda en que cotiza). Porcentajes en tanto por uno (0,06 = 6 %).
```json
{
  "ticker": "ITX.MC", "nombre": "Inditex", "moneda": "EUR", "moneda_precio": "EUR", "tipo_cambio": 1.0,
  "precio": 52.10, "fecha_precio": "10-12-2026",
  "acciones": 3115.4, "deuda_neta": -11517, "otros_ajustes": 0,
  "base": {"ventas": 38632, "impuestos": 0.22, "amortizaciones_pct_ventas": 0.07, "capex_pct_ventas": 0.06,
           "circulante_pct_cambio_ventas": 0.0, "crecimiento_ventas_historico": 0.07},
  "wacc": {"tipo_sin_riesgo": 0.031, "beta": 0.95, "prima_mercado": 0.055, "coste_deuda": 0.035, "impuestos": 0.22},
  "crecimiento_terminal": 0.025,
  "escenarios": {
    "pesimista": {"crecimiento_ventas": [0.03, 0.03, 0.03, 0.03, 0.03], "margen_ebit": [0.18, 0.18, 0.18, 0.18, 0.18]},
    "base":      {"crecimiento_ventas": [0.06, 0.06, 0.055, 0.05, 0.05], "margen_ebit": [0.195, 0.195, 0.195, 0.195, 0.195]},
    "optimista": {"crecimiento_ventas": [0.08, 0.08, 0.075, 0.07, 0.065], "margen_ebit": [0.205, 0.205, 0.21, 0.21, 0.21]}
  }
}
```
- `deuda_neta` negativa = más caja que deuda. Para el WACC también vale `"wacc": {"wacc": 0.085}` si ya está calculado.
- `tipo_cambio`: unidades de la moneda de cotización por cada unidad de la moneda de los informes (1,0 si son la misma).
- Cada escenario puede llevar sus propios `impuestos`, `amortizaciones_pct_ventas`, `capex_pct_ventas` y `circulante_pct_cambio_ventas`.

## `datos.json` (lo escribe el jefe de análisis; lo lee `informe.py`)
```json
{
  "fecha": "10-12-2026",
  "titulo": "Inditex frente a H&M",
  "comparacion": "Solo si son dos empresas: 3-4 frases con cifras.",
  "empresas": [{
    "ticker": "ITX.MC", "nombre": "Inditex", "bolsa": "Madrid", "sector": "Moda", "que_hace": "…",
    "moneda": "EUR", "moneda_precio": "EUR", "precio": 52.10, "fecha_precio": "10-12-2026", "capitalizacion_m": 162000,
    "titular": "…", "claves": ["…", "…", "…"],
    "resultados": { …lo que devolvió el analista de resultados… },
    "competencia": { …lo que devolvió el analista de competencia… },
    "valoracion": { …lo que devolvió el analista de valoración (con "dcf_json")… },
    "riesgos": { …lo que devolvió el analista de riesgos y fechas… },
    "fuentes": [{"titulo": "…", "url": "…", "fecha": "…"}]
  }]
}
```
- `dcf_json` es la ruta al `dcf-TICKER.json`, relativa a `datos.json`: `informe.py` lo lee él solo.
- Lo que falte se deja fuera o en `null`: la página lo enseña como «sin dato».

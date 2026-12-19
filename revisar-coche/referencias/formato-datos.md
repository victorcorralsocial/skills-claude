# Formato de `datos.json` (lo lee `scripts/informe.py`)

Los importes y los km, en números sin símbolo (17850, 84202). Lo que falte se deja fuera o vacío: el informe pone «—».

```json
{
  "coche": "Nissan Qashqai 1.3 DIG-T 140 CV Acenta",
  "coche_corto": "Nissan Qashqai 1.3 DIG-T",
  "detalle": "2019 · 84.202 km · Gasolina · Manual · Madrid",
  "fecha": "02-12-2026",
  "nota": 0,
  "veredicto": "NEGOCIA",
  "frase": "Una frase con la cifra que lo explica.",
  "valor": {"min": 0, "medio": 0, "max": 0},
  "oferta": {"abrir": 0, "tope": 0},
  "ficha": {"precio": 0, "precio_financiado": 0, "km": 0, "anio": "2019", "combustible": "", "cambio": "", "potencia": "",
            "etiqueta": "C", "garantia": "", "vendedor": "Profesional (nombre comercial)", "provincia": "", "extras": "", "enlace": ""},
  "notas": [
    {"nombre": "Precio frente al mercado", "peso": 30, "nota": 0},
    {"nombre": "El modelo y su mantenimiento", "peso": 25, "nota": 0},
    {"nombre": "Papeles y garantía", "peso": 15, "nota": 0},
    {"nombre": "Lo que pagas de verdad", "peso": 15, "nota": 0},
    {"nombre": "El anuncio y la letra pequeña", "peso": 15, "nota": 0}
  ],
  "claves": ["", "", ""],
  "precio": {"lectura": "", "comparables": [{"titulo": "", "anio": "", "km": 0, "precio": 0, "vendedor": "", "fuente": "", "enlace": ""}]},
  "modelo": {"fallos": [{"fallo": "", "cuando": "", "sintoma": "", "coste": "", "frecuencia": ""}],
             "llamadas_revision": [""],
             "mantenimiento": [{"que": "", "cuando_km": "", "coste": "", "estado": ""}],
             "gasto_proximo": 0, "lectura": ""},
  "papeles": {"etiqueta": "", "zbe": "", "itv": "", "informe_dgt": {"que_dice": "", "donde": "", "tasa": ""},
              "garantia": {"anunciada": "", "legal": "", "lectura": ""}, "pedir": [""]},
  "pagas": {"costes": [{"concepto": "", "importe": 0, "nota": ""}], "total_primer_anio": 0,
            "financiacion": {"contado": 0, "precio_financiado": 0, "financiado_total": 0, "sobrecoste": 0, "tae": "", "meses": 0, "cuota": 0,
                             "tin_umbral": "7,5 % TIN", "lectura": ""},
            "seguro": {"min": 0, "max": 0, "fuente": ""}, "lectura": ""},
  "anuncio": {"no_cuadra": [""], "letra_pequena": [{"dice": "", "significa": ""}], "vendedor": ""},
  "preguntas": [""],
  "prueba": [""],
  "fuentes": [{"nombre": "", "enlace": ""}]
}
```

`financiacion`: con cuota y meses del anuncio, rellena `financiado_total` y `sobrecoste` (`costes.py financiacion`); si el precio más bajo solo vale financiando y no hay interés, rellena `precio_financiado` y `tin_umbral` (`costes.py umbral`).

Página a página: 1 portada (nota, veredicto, cuánto vale) · 2 resumen, las 5 notas y la ficha · 3 precio frente al mercado (rango de valor, gráfico de precios, comparables) · 4 el modelo (fallos conocidos, llamadas a revisión, mantenimiento por km) · 5 papeles y lo que pagas (etiqueta, ITV, informe DGT, garantía, costes y financiación) · 6 qué hacer (oferta, letra pequeña, preguntas al vendedor, qué mirar en la prueba, fuentes).

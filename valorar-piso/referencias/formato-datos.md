# Formato de `datos.json` (lo lee `scripts/informe.py`)

Los importes, en números sin símbolo (239000). Lo que falte se deja fuera o vacío: el informe pone «—».

```json
{
  "direccion": "Calle de l'Arquitecte Rodríguez, 52",
  "direccion_corta": "Arquitecte Rodríguez, 52",
  "zona": "Sant Llorenç · Rascanya · València",
  "fecha": "25-11-2026",
  "nota": 58,
  "veredicto": "NEGOCIA",
  "frase": "Una frase con la cifra que lo explica.",
  "valor": {"min": 0, "medio": 0, "max": 0, "eur_m2": 0},
  "oferta": {"abrir": 0, "tope": 0, "venta": 0},
  "ficha": {"precio": 0, "m2": 0, "eur_m2": 0, "habitaciones": 3, "banos": 1, "planta": "9.ª exterior con ascensor",
            "estado": "", "comunidad_mes": 0, "extras": "", "enlace": ""},
  "catastro": {"anio": 1979, "m2_texto": "73, 82 o 91 m² según la puerta", "nota": "Qué comprobar"},
  "notas": [
    {"nombre": "Precio frente a la zona", "peso": 30, "nota": 0},
    {"nombre": "Barrio", "peso": 20, "nota": 0},
    {"nombre": "Números", "peso": 20, "nota": 0},
    {"nombre": "Mercado", "peso": 15, "nota": 0},
    {"nombre": "El piso y su anuncio", "peso": 15, "nota": 0}
  ],
  "claves": ["", "", ""],
  "comparables_lectura": "",
  "comparables": [{"titulo": "", "precio": 0, "m2": 0, "eur_m2": 0, "hab": 3, "planta": "", "fuente": "", "enlace": ""}],
  "referencias_m2": [{"nombre": "", "eur_m2": 0, "enlace": ""}],
  "barrio": {"puntos": [{"nombre": "", "nota": 0, "detalle": ""}], "fuertes": [], "flojos": []},
  "mercado": {"evolucion": [{"periodo": "", "eur_m2": 0}], "serie_fuente": "", "tiempo_venta_dias": 0, "tiempo_venta_fuente": "", "lectura": ""},
  "numeros": {"compra": [{"concepto": "", "importe": 0}],
              "hipoteca": {"importe": 0, "anios": 30, "tipo": "", "cuota": 0, "ahorro_necesario": 0, "nota": ""},
              "alquiler_mes": 0, "rentabilidad_bruta": 0, "rentabilidad_neta": 0, "anios_recuperar": 0, "lectura": ""},
  "anuncio": {"titulo": "", "texto": ""},
  "riesgos": [{"riesgo": "", "que_hacer": ""}],
  "pasos": [""],
  "fuentes": [{"nombre": "", "enlace": ""}]
}
```

Página a página: 1 portada (nota, veredicto, valor) · 2 resumen, las 5 notas y la ficha · 3 precio frente a la zona (rango de valor, gráfico de €/m², comparables) · 4 barrio y mercado · 5 números (compra, hipoteca, alquiler) · 6 qué hacer, riesgos, el anuncio y las fuentes.

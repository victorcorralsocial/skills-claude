# Formato de `datos.json` (lo lee `scripts/informe.py`)

Los importes, en números sin símbolo (18803.86). `sobra` y `negociar`, de más a menos euros; los importes de `faltas`, sin IVA. Lo que falte se deja fuera o vacío: el informe pone «—». Los textos, cortos.

```json
{
  "empresa": "Reformas Ejemplo S.L.",
  "empresa_corta": "Reformas Ejemplo",
  "obra": "Reforma de baño y cocina",
  "lugar": "Zaragoza",
  "numero": "P-2026/0417",
  "fecha_presupuesto": "24-11-2026",
  "validez": "15 días",
  "fecha": "02-12-2026",
  "supuestos": "Vivienda habitual de más de dos años (no lo dice el presupuesto).",
  "nota": 52,
  "veredicto": "NEGOCIA",
  "frase": "Una frase de 30 palabras como mucho, con la cifra que lo explica.",
  "pedido": {"suma_partidas": 0, "recargos": 0, "base": 0, "iva_pct": 21, "iva": 0, "total": 0, "adelanto_pct": 50, "adelanto": 0},
  "deberia_costar": {"min": 0, "max": 0, "nota": "Con IVA del 10 % y sumando lo que falta"},
  "cuentas": "Las cuentas cuadran (o qué no cuadra).",
  "notas": [
    {"nombre": "Los precios", "peso": 35, "nota": 0},
    {"nombre": "Lo que falta", "peso": 20, "nota": 0},
    {"nombre": "El IVA y los papeles", "peso": 15, "nota": 0},
    {"nombre": "Las condiciones", "peso": 20, "nota": 0},
    {"nombre": "La empresa", "peso": 10, "nota": 0}
  ],
  "claves": ["", "", ""],
  "precios_lectura": "",
  "partidas": [{"cod": "1.06", "partida": "Alicatado paredes baño", "ud": "m²", "medicion": 22, "pedido": 58, "ref_min": 35, "ref_max": 45,
                "diferencia_pct": 45, "sobrecoste": 286, "veredicto": "muy caro", "fuente": "CYPE ×1,19", "enlace": ""}],
  "sobra": [{"que": "Alicatado a 58 €/m² (referencia 35-45 €/m²)", "cifra": 286}],
  "faltas": [{"que": "Retirada de escombros y contenedor", "por_que": "", "min": 0, "max": 0}],
  "iva": {"aplicado": 21, "que_toca": "10 %", "por_que": "", "diferencia": 0, "efectivo": "",
          "condiciones": [{"condicion": "", "cumple": "sí|no|no se sabe", "detalle": ""}]},
  "papeles": [""],
  "condiciones": [{"tema": "Forma de pago", "dice": "", "problema": "", "pedir": "", "estado": "bien|flojo|falta"}],
  "empresa_info": {"encontrado": "", "comprobar": [{"que": "", "como": ""}]},
  "negociar": [{"que": "", "ahorro": 0}],
  "preguntas": [""],
  "fuentes": [{"nombre": "", "enlace": ""}]
}
```

Página a página: 1 portada (nota, veredicto, lo que piden y lo que debería costar) · 2 resumen, las 5 notas y la ficha · 3 los precios partida a partida y lo que sobra · 4 lo que falta, el IVA y los papeles · 5 las condiciones y la empresa · 6 qué negociar, las preguntas para el albañil y las fuentes.

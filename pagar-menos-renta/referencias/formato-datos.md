# Formatos

Importes en números, sin símbolo (1500 o 1275.5). Fechas `dd-mm-aaaa`. Todo es **del año 2026 completo**: si un papel trae lo de enero a noviembre, se proyecta el año (la nómina suele traer la «retribución anual prevista» para la retención; si no, acumulado + lo que falta, con las pagas extra). Lo que se suponga se escribe en `supuestos`.

## `hogar.json` (Fase 1, lo lee `scripts/renta.py`)

La foto del año **si no hace nada** (lo que saldría en el borrador). Una entrada por persona que declara (tributación individual; si hay pareja, cada uno la suya).

```json
{
  "año": 2026,
  "supuestos": "Retribución anual sacada de la nómina de noviembre (dato «retribución anual prevista»).",
  "personas": [
    {
      "id": "persona1",
      "etiqueta": "Ella (40 años)",
      "comunidad": "Comunitat Valenciana",
      "edad": 40,
      "trabajo": {"bruto": 46000, "seguridad_social": 2990, "colegio": 0, "sindicato": 0},
      "actividad": {"rendimiento_neto": 0, "simplificada": false},
      "ahorro": {"intereses_dividendos": 180, "ganancias": 3100, "perdidas": 0,
                 "perdidas_pendientes": [{"año": 2022, "importe": 0}]},
      "prevision": {"individual": 0, "empleo_empresa": 600, "empleo_trabajador": 0, "autonomos_ppes": 0,
                    "conyuge": 0, "conyuge_gana_menos_de_8000": false},
      "descendientes": [{"edad": 8, "compartido": true}, {"edad": 2, "compartido": true}],
      "ascendientes": [],
      "discapacidad": 0,
      "deducciones": {"donativos": 120, "donativos_recurrentes": false,
                      "eficiencia_20": 0, "eficiencia_40": 0, "eficiencia_60": 0, "otras_estatales": 0,
                      "autonomicas": []},
      "maternidad": {"hijos_menores_3": 1, "guarderia": 3520},
      "retenciones": 8740,
      "pagos_fraccionados": 0
    }
  ],
  "medidas": []
}
```

- `trabajo.bruto`: todo lo que cobra de la empresa en el año (dinero y especie) **sin** la aportación de la empresa al plan de pensiones, que va en `prevision.empleo_empresa` (el script la suma como rendimiento y la reduce después, como hace Hacienda).
- `actividad.rendimiento_neto`: ingresos − gastos deducibles del año (con la cuota de autónomos), **antes** de los gastos de difícil justificación; con `"simplificada": true` el script aplica el 10 % (máximo 3.000 €) de 2026.
- `ahorro.ganancias` y `perdidas`: lo ya vendido en 2026 (ganancias y pérdidas por separado). `perdidas_pendientes`: las de años anteriores que salen en la renta del año pasado (apartado de pérdidas pendientes de compensar), con su año.
- `descendientes`: menores de 25 que viven con él; `compartido: true` si el otro progenitor también declara (el mínimo se reparte a medias).
- `deducciones.autonomicas`: solo las que el agente 5 haya **confirmado** que le tocan, con el formato de abajo.
- `maternidad`: solo si es la madre (o quien tenga el derecho) de un menor de 3 años y trabaja.

### Una medida (Fase 3)

```json
{"id": "plan_empleo_p1", "persona": "persona1", "que": "Aportar 1.275 € al plan de empleo de su empresa",
 "cambios": {"prevision.empleo_trabajador": 1275}, "tipo": "seguro", "cuando": "antes del 31-12"}
```

- `cambios`: lo que cambia en esa persona. Un número **se suma** a lo que hay (`"ahorro.perdidas": 2400`); una lista se añade (`"deducciones.autonomicas": [ {...} ]`); un texto o `true` se pone tal cual.
- `tipo`: `seguro` (depende solo de hacerlo: aportar, vender, pedir un certificado, meter un gasto que ya se pagó) o `posible` (es un gasto nuevo que puede no querer, como un donativo, o depende de algo que no se sabe).
- `cuando`: `antes del 31-12` o `en abril` (lo que ya se pagó y solo hay que meter en la declaración).
- `fuera_del_total: true` para lo que se calcula solo para enseñar (por ejemplo, demostrar que ya llegó al tope).

### Una deducción autonómica

```json
{"nombre": "Deporte y actividades saludables (C. Valenciana)", "porcentaje": 30, "gasto": 468,
 "maximo": 150, "renta_completa": 54000, "renta_maxima": 60000}
```

`porcentaje` × `gasto`, con `maximo` de deducción. `renta_maxima`: si la base liquidable (general + ahorro) la pasa, no hay deducción. `renta_completa`: por debajo, entera; entre las dos, el máximo baja en línea recta. Para una cantidad fija, `importe_fijo` en lugar de `porcentaje` y `gasto`. Si el límite de renta es otro (por ejemplo, la suma de las bases de los dos padres), compruébalo tú y pon la deducción solo si se cumple.

## La parte de cada agente (Fase 2)

```json
{
  "agente": "planes de pensiones",
  "medidas": [
    {"persona": "persona1", "que": "Aportar 1.275 € al plan de empleo de su empresa (la empresa pone 600 €)",
     "cambios": {"prevision.empleo_trabajador": 1275}, "tipo": "seguro", "cuando": "antes del 31-12",
     "fecha_limite": "31-12-2026", "como": "Pídelo a RR. HH. o a la gestora del plan: aportación extraordinaria del partícipe.",
     "otra_cara": "No es gratis: tributa al rescatarlo. El dinero queda en el plan.",
     "norma": "LIRPF art. 52.1.b", "enlace": "https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764#a52"}
  ],
  "no_aplica": [{"que": "Plan individual de persona3", "por_que": "Ya aportó 1.500 € en marzo: está en el tope."}],
  "comprobar": ["Lo que no se puede saber con los papeles y hay que preguntar"],
  "fuentes": [{"nombre": "", "enlace": ""}]
}
```

Los agentes **no calculan el ahorro**: proponen el cambio y el script lo calcula.

## `datos.json` (Fase 3, lo lee `scripts/informe.py`)

```json
{
  "fecha": "06-12-2026",
  "hogar": "Comunitat Valenciana · pareja con 2 hijos (8 y 2 años)",
  "supuestos": "",
  "impuesto_sin_hacer_nada": 15596.65,
  "impuesto_haciendolo": 12091.52,
  "ahorro_antes_31": 3505.13,
  "ahorro_antes_31_seguro": 3401.13,
  "ahorro_abril": 224.88,
  "ahorro_futuro": 0,
  "frase": "Una frase de 25 palabras como mucho, con la cifra y la fecha.",
  "claves": ["", "", ""],
  "personas": [{"etiqueta": "Ella", "impuesto_antes": 9360.40, "impuesto_despues": 7032.28,
                "resultado_antes": -1579.60, "resultado_despues": -4005.12, "tipo_marginal": 35.5}],
  "medidas": [{"grupo": "pensiones|inversiones|vivienda|familia|comunidad", "persona": "Ella", "que": "",
               "ahorro": 452.62, "ahorro_futuro": 0, "tipo": "seguro", "cuando": "antes del 31-12",
               "fecha_limite": "", "como": "", "otra_cara": "", "norma": "", "enlace": ""}],
  "no_aplica": [{"que": "", "por_que": ""}],
  "calendario": [{"fecha": "29-12-2026", "que": "Última aportación al plan (mira la fecha de corte de tu gestora)"}],
  "pasos": [{"para": "RR. HH. o la gestora del plan de empleo", "asunto": "", "canal": "correo", "texto": ""}],
  "fuentes": [{"nombre": "", "enlace": ""}]
}
```

`fecha_limite`: **solo la fecha** (dd-mm-aaaa); la explicación va en `como`. `que`: una frase de 90 caracteres como mucho. `resultado`: positivo = a pagar en la declaración; negativo = a devolver. `grupo` decide en qué página sale cada medida: 3 pensiones, 4 inversiones, 5 vivienda, familia, donativos y comunidad (con «lo que no te toca y por qué»).

Página a página: 1 portada (cuánto pagas de menos si lo haces antes del 31-12) · 2 resumen: las claves, cada persona antes y después, y el calendario · 3 planes de pensiones · 4 inversiones · 5 vivienda, familia, donativos y deducciones de tu comunidad, y lo que no te toca · 6 los pasos y mensajes listos, la otra cara y las fuentes.

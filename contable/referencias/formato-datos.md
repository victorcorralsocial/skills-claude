# Formatos de los archivos

Todos se escriben **con la herramienta de escribir archivos** (Write), en la carpeta de trabajo (la de los tickets o la que diga la persona). Importes en número con punto decimal (`49.55`), fechas `AAAA-MM-DD`, `null` cuando no se sabe. **Nunca inventes un dato que no se lee:** `null` y `"legible": false`.

## 1. `gastos.json` (lo que copias de cada documento, tal cual sale)

```json
{
  "titular": {"nombre": "[titular]", "nif": "12345678Z", "actividad": "Diseño gráfico", "tipo": "profesional"},
  "periodo": "2026-11",
  "documentos": [
    {
      "id": "01",
      "archivo": "IMG_20261103_084655.jpg",
      "legible": true,
      "tipo_doc": "ticket",
      "emisor": "Nombre que pone el documento",
      "nif_emisor": "B12345678",
      "pais_emisor": "ES",
      "numero": "T-2026/118342",
      "fecha": "2026-11-03",
      "destinatario": null,
      "nif_destinatario": null,
      "concepto": "Gasóleo A, 38,46 L",
      "lineas_iva": [{"tipo": 21, "base": 49.55, "cuota": 10.41}],
      "total": 59.96
    }
  ]
}
```

- `titular.nombre`: pon siempre `"[titular]"` (no copies el nombre). El **NIF sí** hace falta para ver si la factura es a su nombre; no lo repitas en el chat.
- `tipo` del titular: `profesional` (actividad del art. 95 de la LIRPF: diseñadores, consultores, abogados…) o `empresario`.
- `tipo_doc`: `factura_completa` · `factura_simplificada` (ticket con tus datos y la cuota aparte) · `ticket` · `factura_extranjera` · `otro` (recibo, albarán, justificante de pago).
- `pais_emisor`: código de dos letras (`ES`, `IE`, `US`…). Si el NIF empieza por otro país (IE…, DE…), ese.
- `destinatario` / `nif_destinatario`: a nombre de quién está (si no sale, `null`). Si es el titular, pon `"[titular]"` en el nombre y su NIF.
- `lineas_iva`: una por tipo. Copia lo que pone: `base` y `cuota` si salen; si solo sale el total con «IVA incluido» al 10 %, `{"tipo": 10}`; si un ticket da el importe con IVA de cada tipo, `{"tipo": 4, "con_iva": 26.26}`. Factura extranjera sin IVA: `{"tipo": 0, "base": 23.99, "cuota": 0}`.
- Copia las cifras **aunque te parezcan mal**: el script es el que avisa.

## 2. `revision.json` (lo escribe `gastos.py revisar`; no lo toques)

Por documento: el IVA rehecho (`iva`: tipo, base, cuota, cuota correcta), `isp` si hay inversión del sujeto pasivo, `duplicado_de` y `avisos` con código y texto: `ILEGIBLE`, `CUENTA_IVA`, `TIPO_RARO`, `TOTAL_NO_CUADRA`, `SIN_NIF_EMISOR`, `NIF_EMISOR_RARO`, `OTRO_DESTINATARIO`, `TICKET_SIN_TUS_DATOS`, `SIMPLIFICADA_ALTA`, `ISP_UE`, `ISP_FUERA_UE`, `DUPLICADO`, `FUERA_DE_PERIODO`, `FECHA_FUTURA`.

## 3. La parte de cada agente (bloque ```json al final de su respuesta)

```json
{
  "agente": "iva",
  "documentos": [
    {"id": "01", "veredicto": "no", "iva_deducible": 0, "gasto_deducible": null, "categoria": null,
     "motivo": "Ticket sin tus datos: el IVA no se deduce.", "que_hacer": "Pide factura con tu NIF si el coche es solo de trabajo.",
     "norma": "RF art. 7.2; LIVA art. 97", "pregunta": null}
  ],
  "mensajes": []
}
```

- `veredicto`: `listo` · `revisar` · `no` · `duplicado` · `ilegible`.
- Cada agente rellena **solo lo suyo**: el de IVA, `iva_deducible`; el de la renta, `gasto_deducible` y `categoria`; los demás pueden dejarlos en `null`.
- `pregunta`: si la decisión depende de algo que solo sabe la persona («¿con quién comiste?»), escríbela.
- `mensajes` (solo el agente 4): `[{"para": "Proveedor", "asunto": "…", "texto": "…"}]`, con huecos `[así]` para lo personal.

## 4. `decision.json` (lo que juntas tú y pasa al Excel)

Lo mismo que `gastos.json`, con estos campos más por documento y aplanando el IVA en `base`, `tipo_iva` y `cuota` (si hay varios tipos, la suma de bases y cuotas y `tipo_iva` el principal):

```json
{
  "titular": {"nombre": "[titular]", "nif": "12345678Z", "actividad": "Diseño gráfico", "tipo": "profesional"},
  "periodo": "2026-11",
  "trimestre": "4T",
  "supuestos": ["Eres profesional en estimación directa simplificada, en territorio común.", "El coche lo usas también para lo personal."],
  "documentos": [
    {
      "id": "10", "archivo": "Invoice-INV-IE-2026-77120.pdf", "fecha": "2026-11-14",
      "emisor": "Proveedor Ltd.", "nif_emisor": "IE1234567X", "pais_emisor": "IE", "numero": "INV-77120",
      "tipo_doc": "factura_extranjera", "concepto": "Software, plan mensual",
      "base": 23.99, "tipo_iva": 0, "cuota": 0, "total": 23.99,
      "estado": "listo", "categoria": "G22",
      "iva_deducible": 5.04, "gasto_deducible": 23.99,
      "isp": {"base": 23.99, "tipo": 21, "cuota": 5.04, "casillas": "303: 10-11 y 36-37; modelo 349"},
      "motivo": "Proveedor de Irlanda sin IVA: inversión del sujeto pasivo.",
      "que_hacer": "Que el gestor lo meta en el 303 y en el 349.",
      "norma": "LIVA arts. 69 y 84; RIVA art. 79"
    }
  ],
  "mensajes": [{"para": "Proveedor, S.L.", "asunto": "Factura 123: IVA mal calculado", "texto": "Hola:\n…"}]
}
```

- `estado`: `listo` (entra entero) · `revisar` (falta un dato o una decisión de la persona) · `no` (no deduce o no vale) · `duplicado` · `ilegible`.
- En `no`, `duplicado` e `ilegible`, `iva_deducible` y `gasto_deducible` van a 0 (el script lo exige).
- `iva_deducible` nunca más que la cuota (salvo inversión del sujeto pasivo, que va en `isp`).
- `gasto_deducible`: base + el IVA que no se deduce, si el gasto desgrava (un taxi con ticket de 14,30 € → 14,30).
- `categoria`: uno de los códigos de `normas.md` §4.
- En `revisar` pon solo lo que ya es seguro (por ejemplo, la base de una factura con la cuota mal calculada: el gasto sí, el IVA no hasta la rectificativa). El Excel suma en los totales todo lo que haya en `iva_deducible` y `gasto_deducible`, sea cual sea el estado.

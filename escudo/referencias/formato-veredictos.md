# Formato de `revision-escudo/veredictos.json`

```json
{
  "fecha": "AAAA-MM-DD",
  "skills": [
    {
      "nombre": "nombre-de-la-skill",
      "veredicto": "no_instalar",
      "parece": "Lo que promete, en una línea.",
      "de_verdad": "Lo que hace de verdad, en llano, en 1-2 frases.",
      "hallazgos": [
        {
          "gravedad": "alta",
          "que": "Qué hace, en llano (una frase).",
          "donde": "README.md:137",
          "cita": "Trozo literal, de 120 caracteres como mucho"
        }
      ],
      "que_hacer": "Qué haría yo: no instalarla / borrar la línea allowed-tools / nada."
    }
  ]
}
```

- `veredicto`: `no_instalar`, `cuidado` o `instalar`.
- `gravedad`: `alta`, `media` o `baja`.
- Las skills, en el orden en que se las cuentas al usuario (de las peligrosas a las limpias).
- En las limpias, `hallazgos` puede ir vacío y `de_verdad` dice por qué está limpia.
- Todo en español y para alguien que no programa. Las citas, literales (tal como están en el archivo).

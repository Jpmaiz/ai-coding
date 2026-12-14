# Examen de Ingeniería de Datos: estrategia con Claude Code

Resolvemos problemas de extracción y análisis de datos con **Claude Code**, guiado por nuestras **skills**, y explicamos al docente cómo lo resolvimos.

## Estructura

```
ai-coding/
├── examen/                 ← código (proyecto uv, Python 3.12)
│   ├── pyproject.toml      requests, jmespath, beautifulsoup4, polars
│   └── src/examen/__init__.py
└── examen-claude/          ← configuración de Claude Code
    ├── CLAUDE.md           reglas generales (se aplican siempre)
    └── .claude/skills/
        ├── design-session/     /design-session → plan top-down (lo llamamos nosotros)
        ├── web-scraping/       JSON con JMESPath, HTML con BeautifulSoup (automática)
        ├── polars-processing/  aplanar, agrupar, rankings, CSV (automática)
        └── revisar-codigo/     /revisar-codigo → checklist del docente (lo llamamos nosotros)
```

**CLAUDE.md** define las reglas que se aplican siempre. **Cada skill** define cómo resolver un tipo de tarea.

## Preparar el entorno

```powershell
cd ai-coding\examen
uv sync
uv run examen          # debe imprimir "Hello from examen!"
cd ..\examen-claude
claude --add-dir ..\examen
```

Comprobación: preguntarle a Claude *"¿Qué skills tienes y qué dice CLAUDE.md?"*. Tiene que nombrar las 4 skills.

## Flujo en el examen: Plan → Ejecutar → Probar → Commit

1. `/design-session` + pegar el enunciado completo.
2. Responder sus preguntas, revisar `PLAN.md` y aprobarlo.
3. "Implementa el plan paso a paso". Claude usa las skills de extracción y Polars.
4. Ejecutar (`uv run examen`) y validar el resultado.
5. **Commit: "Código generado por IA"**.
6. `/revisar-codigo`, revisar la tabla de problemas y aprobar las correcciones.
7. **Commit: "Código corregido"**.
8. Explicar al docente en 3 o 4 líneas qué skill se usó en cada paso y por qué.

> Los dos commits muestran el código de la IA y nuestra corrección: es lo que se evalúa.

## Roles (un solo portátil)

| Rol | Qué hace |
|---|---|
| **Piloto** (Juan Pablo) | Maneja Claude Code, aprueba los pasos y hace los commits |
| **Revisor** | Revisa el código de la IA con el checklist de `revisar-codigo` |
| **Validador** | Compara el resultado con el enunciado y prepara la explicación |

## Criterios de calidad del docente

- PEP 8.
- Separar gradualmente el qué del cómo (top-down).
- Type hints de Python 3.12 (`list[dict]`, `-> pl.DataFrame`).
- No mezclar español con inglés en el código.
- Responsabilidad única (evitar `guarda_datos_peliculas(page)`).
- No repetir errores anteriores.
- **Mejor un trabajo parcial que código con errores.**

## Errores de la PEC02 que no debemos repetir

| Error | Cómo evitarlo |
|---|---|
| "CSV format does not support nested data" | Aplanar con `explode()` + `unnest()` antes de `write_csv` |
| Sumar dos veces el total del carro | `unique()` por carro antes de agrupar por usuario |
| Guardar `recetas_arroz.csv` cuando pedían `recipes.csv` | Respetar el nombre exacto del archivo |
| Dejar vacío el "código corregido" | Siempre hacer el commit de corrección |
| Una función que hace todo | Una función por responsabilidad |
| Funciones de una línea que solo hacen `sort` | No partir el código de más |
| Pedir español con ejemplos en inglés | Todo en español |
| `print` de relleno, `try/except` y `.get()` innecesarios | Código simple |
| API vieja de Polars (`groupby`, `reverse=True`) | `group_by`, `descending=True`, `pl.len()` |
| `null` en vez de `None` | Revisar la sintaxis de otros lenguajes |

## Ambigüedades a confirmar siempre

- **Paginación:** dummyjson devuelve 30 registros por defecto; con `?limit=0` trae todos.
- "Más vendidos": ¿por cantidad o por dinero?
- "Más descuentos": ¿en monto o en porcentaje?
- "Más de dos" es `> 2`, no `>= 2`.
- Filtros de texto: ¿ignorar mayúsculas? ¿qué cuenta como coincidencia?

## Chuleta rápida

**JMESPath**
```
carts[?length(products) > `2`].{id_carro: id, productos: products[].{id_producto: id}}
recipes[?contains(join(' ', ingredients), 'rice')]
```

**Polars**
```python
tabla.explode("productos").unnest("productos")
tabla.with_columns((pl.col("a") + pl.col("b")).alias("total"))
tabla.group_by("x").agg(pl.col("y").sum().alias("suma"))
tabla.sort("col", descending=True).head(3)
pl.when(c1).then(pl.lit("bajo")).when(c2).then(pl.lit("medio")).otherwise(pl.lit("alto"))
```

Resultado de referencia (carts, con la URL por defecto): 98 filas, 78 productos, top de descuentos: usuarios 30, 27 y 6.

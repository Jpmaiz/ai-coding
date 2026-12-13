---
name: polars-processing
description: Construye, aplana, transforma, analiza y exporta datos tabulares con Polars (API actual). Usar para crear el CSV y responder preguntas de análisis.
---

# Usar solo la API actual de Polars (≥ 1.0)

| No usar (versión vieja) | Usar |
|---|---|
| `groupby` | `group_by` |
| `sort(reverse=True)` | `sort(descending=True)` |
| `with_column` | `with_columns` |
| `pl.count()` | `pl.len()` |
| `str.lengths()` | `str.len_chars()` |
| `with_row_count()` | `with_row_index()` |
| `melt` | `unpivot` |
| `apply` | `map_elements` (evitar) |
| `join(how="outer")` | `join(how="full")` |

# Recetas

- **Crear:** `pl.DataFrame(registros)`
- **Aplanar listas anidadas** (necesario antes de `write_csv`):
  `tabla.explode("productos").unnest("productos")`
- **Guardar y leer:** `write_csv("nombre_exacto.csv")`, `pl.read_csv(...)`
- **Enteros con nulos:** una columna `int` con `null` se exporta como `float` (`123.0`). Antes de `write_csv`, usa `fill_null` o `cast` si el enunciado espera enteros.
- **Columna calculada:** `with_columns((pl.col("a") + pl.col("b")).alias("total"))`
- **Agrupar:** `group_by("x").agg(pl.col("y").sum().alias("suma_y"))`
- **Contar por grupo:** `group_by("x").agg(pl.len().alias("cantidad"))`
- **Ranking y top N:** `sort("col", descending=True).head(3)`
- **Categorías:**
  `pl.when(cond1).then(pl.lit("bajo")).when(cond2).then(pl.lit("medio")).otherwise(pl.lit("alto"))`
- **Texto a número:** `pl.col("c").str.replace_all(",", "").cast(pl.Int64)`

# Evitar el doble conteo

Después de aplanar, los campos del registro padre (por ejemplo, el total del carro) se repiten en cada fila hija. Antes de sumarlos, quita los duplicados:
`tabla.select("id_carro", "id_usuario", "total_carro", "total_con_descuento").unique()`

# Reglas

- Expresiones encadenadas, sin bucles `for` sobre filas.
- Una función por paso con significado (por ejemplo, calcular el descuento, agrupar por usuario, obtener el top). Sin funciones triviales de una sola llamada.
- Nombres descriptivos: no usar `df`, `data` ni `resultado`. Usar `tabla_carros`, `ranking_productos`.
- Valida: `shape`, `schema`, que no queden columnas `list` o `struct` antes del CSV, y que los resultados sean razonables.

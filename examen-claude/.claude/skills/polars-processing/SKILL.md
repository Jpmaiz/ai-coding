---
name: polars-processing
description: Construye, aplana, transforma, analiza y exporta datos tabulares con Polars (API actual). Usar para crear el CSV y responder preguntas de análisis.
---

# Usar solo lo visto en los notebooks

Usa los métodos tal como aparecen en las skills (`group_by`, `with_columns`, `pl.len()`, `sort(descending=True)`). No traigas métodos o parámetros de otras fuentes: si algo no aparece en ninguna skill, pregunta antes de usarlo.

# Los cálculos se hacen siempre en Polars

Todo cálculo del análisis (columnas derivadas, sumas, promedios, conteos, rankings) se hace con expresiones de Polars sobre la tabla. No usar `min`, `max`, `sorted`, `lambda` ni bucles de Python sobre los registros: el enunciado pide el análisis "empleando Polars".

# Reglas de `with_columns`

- **Nombre nuevo (con `alias`) agrega** una columna al final; **nombre existente reemplaza** esa columna. Usa `alias` para no pisar columnas originales sin querer.
- Las expresiones de un mismo `with_columns` se calculan en paralelo y **no se ven entre sí**: si una columna nueva depende de otra nueva, encadena dos `with_columns`.

# Recetas

- **Crear:** `pl.DataFrame(registros)`
- **Aplanar listas anidadas** (necesario antes de `write_csv`):
  `tabla.explode("productos").unnest("productos")`
  ⚠️ `explode` **no se vio en clase** (`unnest` sí, en Datos Faltantes): usarlo solo si el enunciado pide una fila por cada elemento de una lista anidada, y declararlo en el plan para que el usuario lo apruebe.
  Las columnas quedan en el orden de la expresión JMESPath: no hace falta un `select` para reordenarlas.
- **Guardar y leer:** `write_csv("nombre_exacto.csv")`, `pl.read_csv(...)`
- **Tipos al exportar:** revisa el `schema` antes de `write_csv`. Polars admite enteros con nulos (se exportan vacíos, no como `123.0`). Solo si una columna que debería ser entera sale `Float64` (porque el JSON mezcla enteros y decimales), usa `cast(pl.Int64)`, y solo si el enunciado espera enteros.
- **Columna calculada:** `with_columns((pl.col("a") + pl.col("b")).alias("total"))`
- **Agrupar:** `group_by("x").agg(pl.col("y").sum().alias("suma_y"))`
- **Contar por grupo:** `group_by("x").agg(pl.len().alias("cantidad"))`
- **Ranking y top N, con desempate:** `sort(["cantidad", "nombre"], descending=[True, False]).head(3)`
  Siempre agrega un segundo criterio de orden (por ejemplo, el nombre o el id) antes de `head(N)`: sin desempate, las filas empatadas salen en un orden que puede cambiar entre ejecuciones.
- **Top N por grupo (o "el mayor de cada grupo", N = 1):** `sort(["cantidad", "nombre"], descending=[True, False]).group_by("grupo", maintain_order=True).head(N)`
- **Juntar dos fuentes** (por ejemplo posts y usuarios): `tabla_posts.join(tabla_usuarios, on="id_usuario", how="left")`. `left` conserva todas las filas de la tabla principal; `inner` solo las que tienen pareja. Lo decide el enunciado (ver `polars-joins-y-reshaping`).
- **Categorías:**
  `pl.when(cond1).then(pl.lit("bajo")).when(cond2).then(pl.lit("medio")).otherwise(pl.lit("alto"))`
  Gana la primera condición que se cumple: en rangos, de menor a mayor. Textos siempre con `pl.lit`.
- **Texto a número:** `pl.col("c").str.replace_all(",", "").cast(pl.Int64)`

# Decisiones con `group_by`

- **`filter` antes o después:** si la condición es sobre **cada fila** ("ventas mayores a 100"), `filter` **antes** del `group_by`. Si es sobre el **resultado del grupo** ("productos con ingresos totales mayores a 100"), `filter` **después** del `agg` (como `HAVING` en SQL).
- **`group_by` u `over`:** si piden un **resumen** (una fila por grupo), `group_by().agg()`. Si piden **conservar cada fila** con un dato de su grupo (por ejemplo, el % del total del grupo), `over` en `with_columns`. Para **el mayor o el top N de cada grupo**, usar el patrón de rankings (no `over`).
- **Lista en el resultado:** si aparece una columna `list[...]` que no se pidió, faltó la agregación.

# Evitar el doble conteo

Después de aplanar, los campos del registro padre (por ejemplo, el total del carro) se repiten en cada fila hija. Antes de sumarlos, quita los duplicados:
`tabla.select("id_carro", "id_usuario", "total_carro", "total_con_descuento").unique()`
o bien `tabla.unique(subset=["id_carro"])` (una fila por carro, mirando solo esa columna). `unique()` sin `subset` solo quita filas idénticas en todas las columnas.

# Reglas

- Expresiones encadenadas, sin bucles `for` sobre filas.
- `group_by` no garantiza el orden de los grupos: ordena con `sort` (con desempate) solo si el enunciado pide un orden.
- Nulos: no rellenar ni eliminar (`fill_null`, `drop_nulls`) salvo que el enunciado lo pida o el valor tenga sentido (0 ventas sí; 0 de promedio no).
- Una función por paso con significado (por ejemplo, calcular el descuento, agrupar por usuario, obtener el top). Sin funciones que no agregan significado.
- Nombres descriptivos: no usar `df`, `data` ni `resultado`. Usar `tabla_carros`, `ranking_productos`.
- Valida: `shape`, `schema`, que no queden columnas `list` o `struct` antes del CSV, y que los resultados sean razonables.

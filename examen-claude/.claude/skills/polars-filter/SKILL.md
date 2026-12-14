---
name: polars-filter
description: Filter and partition Polars DataFrames using `filter`, `remove`, relational/logical operators, `is_in`, `is_between`, `.str` and `.dt` predicates, null-safe predicates (`is_null`, `is_not_null`, `eq_missing`, `ne_missing`), uniqueness predicates (`is_unique`, `is_duplicated`, `is_first_distinct`, `is_last_distinct`), conditional `pl.when().then().otherwise()`, and `partition_by` strictly as taught in `02_05_El_contexto_ejecución_filter.ipynb`. Activate whenever filtering rows, writing conditionals, or splitting DataFrames by group keys.
---

# Polars: Filtrado (`filter`), Condicionales (`when/then`) y Particionado

**Notebook fuente:** `02_05_El_contexto_ejecución_filter.ipynb`.  
**Restricción de examen:** Utilizar únicamente los operadores, predicados y métodos documentados en esta skill.
**Regla de estilo:** usar la solución más simple que resuelva el enunciado (no usar funciones avanzadas si basta una simple). Los ejemplos usan los nombres del notebook, a veces en inglés; en el código del examen, todos los nombres van en español y sin ñ ni tildes.

---

## 1. Fundamentos de `filter` y `remove`

- `df.filter(expr)` conserva filas donde `expr` evalúa a `True` (equivalente a `WHERE` en SQL). La expresión **debe ser booleana** (otro tipo produce error).
- `df.remove(expr)` realiza la lógica inversa: **excluye** filas donde `expr` es `True`. Diferencia con nulos: `remove` **conserva** las filas donde `expr` da `null`; `filter` las descarta (ver sección 4).
- **Operadores relacionales (y métodos equivalentes):** `==` (`eq`), `!=` (`ne`), `<` (`lt`), `<=` (`le`), `>` (`gt`), `>=` (`ge`).
- **Operadores lógicos (NUNCA usar `and`, `or`, `not` de Python):**
  - `&` (AND — tiene mayor precedencia que `|`). **Envolver siempre cada comparación en paréntesis:** `(pl.col("a") > 4) & (pl.col("b") == 12)`. Sin paréntesis da `TypeError: the truth value of an Expr is ambiguous`.
  - `|` (OR).
  - `^` (XOR / OR exclusivo: verdadero solo si se cumple **exactamente una** de las dos condiciones; equivalente `.xor()`).
  - `~` (NOT / negación).
- **Columnas booleanas directas:** `df.filter(pl.col("iced"))` y `df.filter(~pl.col("iced"))`.

---

## 2. Predicados de Pertenencia, Rangos y Texto

- **Pertenencia (`is_in`):**
  ```python
  coffees.filter(pl.col("coffee_name").is_in(["Americano", "Espresso"]))
  ```
  La lista debe ser **del mismo tipo** que la columna. (El ejemplo del notebook `pl.col("size").is_in(["M", "L"])` da error: `size` es numérico.)
- **Rangos (`is_between`):** incluye ambos extremos por defecto (`closed="both"`; otras opciones: `"left"`, `"right"`, `"none"`):
  ```python
  coffees.filter(pl.col("price").is_between(3, 5))
  ```
- **Texto (`.str`):**
  ```python
  coffees.filter(pl.col("coffee_name").str.starts_with("C"))
  coffees.filter(pl.col("coffee_name").str.contains("(?i)latte|brew"))  # soporta regex
  ```
  **Distinguen mayúsculas**, igual que `==` y que `contains` de JMESPath. `(?i)` al inicio las ignora. Una tabla vacía sin error suele ser una mayúscula mal escrita.

---

## 3. Filtrado con Fechas y Horas

- Al leer un CSV con `try_parse_dates=True`, los `Datetime` sin zona horaria son **naive** (sin zona asumida).
- **TRAMPA CRÍTICA:** Polars **NO** permite comparar una columna `Date`/`Datetime` contra un `str` (`pl.col("time_of_purchase") >= "2025-06-01"` lanza `InvalidOperationError`).
- Usar objetos de `datetime` de Python o constructores de Polars (`pl.date` / `pl.datetime` — nota: `pl.date` es función/expresión, distinto al tipo `pl.Date`):
  ```python
  import datetime as dt

  coffees.filter(pl.col("time_of_purchase") >= dt.date(2025, 6, 1))
  coffees.filter(pl.col("time_of_purchase") >= pl.date(2025, 6, 1))  # asume 00:00:00
  coffees.filter(pl.col("time_of_purchase") >= dt.datetime(2025, 6, 1, 12, 30, 45))
  coffees.filter(pl.col("time_of_purchase") >= pl.datetime(2025, 6, 1, 12, 30, 45))
  coffees.filter(
      pl.col("time_of_purchase").is_between(
          dt.datetime(2025, 6, 1, 9), dt.datetime(2025, 6, 1, 16)
      )
  )
  ```
- **Componentes temporales con `.dt`:**
  ```python
  coffees.filter(pl.col("time_of_purchase").dt.hour() < 9)
  coffees.filter(pl.col("time_of_purchase").dt.time() < dt.time(9, 0))
  ```

---

## 4. Filtrado con Valores Faltantes (`null`)

**Punto delicado:** cualquier comparación normal (`==`, `!=`) con `null` devuelve `null`, y `filter` **descarta** las filas donde la condición es `null`.

- `pl.col("coffee_name") != "Mocha"` **descarta también los nulos** (notebook: 860 filas en vez de 866).
- `coffees.remove(pl.col("coffee_name") == "Mocha")` **conserva** los nulos (866 filas).
- Para conservar todo lo que no sea `"Mocha"` **incluyendo nulos**: `pl.col("coffee_name").ne_missing("Mocha")`.
- `pl.col("coffee_name").eq(None)` **no funciona** -> usar `.eq_missing(None)` o la forma idiomática:
  - `coffees.filter(pl.col("coffee_name").is_null())`
  - `coffees.filter(pl.col("coffee_name").is_not_null())`

---

## 5. Filtrado de Valores Únicos y Duplicados

- `pl.col("col").is_unique()`: `True` solo para valores que aparecen **exactamente 1 vez** en toda la columna.
- `pl.col("col").is_duplicated()`: `True` para todas las filas cuyo valor aparece **más de 1 vez** (incluye la primera aparición).
- `pl.col("col").is_first_distinct()`: `True` solo en la **primera aparición** de cada valor distinto (uno por categoría; útil para "primer registro" si el DF está ordenado).
- `pl.col("col").is_last_distinct()`: `True` solo en la **última aparición** de cada valor distinto (útil para "registro más reciente" si el DF está ordenado por tiempo).
- **En el examen**, para "el primero, el último o el mayor de cada grupo", usar el patrón único del proyecto (ver `polars-groupby`): `sort([valor, nombre_o_id], descending=[True, False]).group_by(grupo, maintain_order=True).head(N)`. `is_first_distinct` da lo mismo con N = 1, pero no sirve para N > 1.

---

## 6. Expresiones Condicionales: `pl.when`, `.then`, `.otherwise`

Equivalente a `if-elif-else` o `CASE WHEN` de SQL. Va dentro de `with_columns`: **no quita filas**, agrega una columna.

- **Textos con `pl.lit(...)`:** en `then`/`otherwise` un texto suelto se interpreta como **nombre de columna** (`.then("caro")` da `ColumnNotFoundError`).
- **Gana el primer `when` que se cumple.** En rangos, ordenar las condiciones de menor a mayor (`< 3`, luego `<= 5`); al revés, una categoría nunca aparece y no hay error.
- **Sin `.otherwise(...)`**, las filas que no cumplen ninguna condición reciben `null`.
- Si la condición da `null` (valor nulo), la fila pasa al siguiente `when` o al `otherwise`.

```python
coffees.with_columns(
    pl.when(pl.col("milk_type") == "Oat")
      .then(pl.lit("Creamy"))
    .when(pl.col("milk_type") == "Almond")
      .then(pl.lit("Watery"))
    .otherwise(pl.lit("Delicious"))
    .alias("description")
)
```

---

## 7. Particionado de DataFrames (`partition_by`)

**No usar en el examen** salvo que el enunciado pida tablas separadas: devuelve una lista o un diccionario de tablas, que no se guarda en un CSV. Para resultados por grupo, usar `group_by`.

Divide un `DataFrame` en varios según los valores únicos de una o más columnas (acepta nombres `str` o `list[str]`, **no** expresiones):

- **Como lista:** `coffees.partition_by("coffee_name")`
- **Como diccionario (`as_dict=True`):** las claves son **siempre tuplas** (para soportar particionamiento por múltiples columnas):
  ```python
  por_cafe = coffees.partition_by("coffee_name", as_dict=True)
  por_cafe[("Mocha",)]

  por_cafe_leche = coffees.partition_by(["coffee_name", "milk_type"], as_dict=True)
  por_cafe_leche[("Americano", "Soy")]
  ```

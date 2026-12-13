# PLAN

## 1. Requisitos literales

- **Fuente:** `https://dummyjson.com/products` (JSON)
- **Salida CSV:** `reviews.csv`
- **Campos del CSV (en este orden):**
  - `id` del producto
  - `title` del producto
  - `category` del producto
  - `price` del producto
  - `rating` de la reseña
  - `reviewerName` de la reseña
- **Filtro de productos:** `stock < 50` (menor estricto)
- **Librerias obligatorias:** `requests`, `jmespath`, `polars`
- **Analisis con Polars:**
  1. Promedio de `rating` de resenas por `category`, orden **descendente** por el promedio.
  2. Conteo de resenas por nivel:
     - `baja`: `rating < 3`
     - `media`: `rating >= 3` y `rating < 5`
     - `alta`: `rating == 5`

## 2. Hallazgos de la fuente

- API devuelve `{products, total, skip, limit}`. `total = 194`, `limit` por defecto `30`, pero con `?limit=0` trae todos los productos (194).
- Cada producto tiene `id, title, category, price, stock, reviews[*]`. Cada `review` trae `rating` (entero 1..5), `comment`, `date`, `reviewerName`, `reviewerEmail`.
- Tras aplicar `stock < 50`: **92 productos**, **276 resenas** (3 por producto). Todos los filtrados tienen resenas.
- `rating` es entero en toda la muestra -> `rating == 5` es comparacion exacta sin riesgo de punto flotante.

## 3. Decisiones y supuestos

- **URL con `?limit=0`** para traer los 194 productos en una sola llamada.
- **Los analisis Polars se calculan sobre `reviews.csv`** (resenas de productos con `stock < 50`), porque el enunciado encadena los pasos con "Luego".
- **CSV:** una fila por resena (producto x resena). 6 columnas en el orden pedido.
- **Nombres de columnas del CSV (en espanol, sin tildes ni n):** `id_producto, titulo, categoria, precio, calificacion, nombre_revisor`. El nombre del archivo (`reviews.csv`) se mantiene porque lo fija el enunciado.
- **Aplanado de resenas:** se hace con **Polars** (`explode` + `unnest`), no en Python.

## 4. Diseno top-down

### Nivel 1 - el que (`main`)

1. Obtener productos desde la API.
2. Extraer con JMESPath los productos filtrados con sus resenas anidadas y los campos ya renombrados a espanol.
3. Construir la tabla aplanada de resenas con Polars.
4. Guardar `reviews.csv`.
5. Calcular y mostrar el promedio de calificacion por categoria (descendente).
6. Calcular y mostrar el conteo de resenas por nivel.

### Nivel 2 - el como (funciones)

```python
def obtener_productos(url: str) -> list[dict]: ...
def extraer_productos_con_resenas(productos: list[dict]) -> list[dict]: ...
def construir_tabla_resenas(productos_con_resenas: list[dict]) -> pl.DataFrame: ...
def guardar_csv(tabla: pl.DataFrame, ruta: str) -> None: ...
def promedio_calificacion_por_categoria(resenas: pl.DataFrame) -> pl.DataFrame: ...
def conteo_por_nivel(resenas: pl.DataFrame) -> pl.DataFrame: ...
def main() -> None: ...
```

Responsabilidades:
- `obtener_productos`: `GET` con `?limit=0` y devuelve `data["products"]`.
- `extraer_productos_con_resenas`: aplica la expresion JMESPath; devuelve una lista de productos filtrados con los campos renombrados y las resenas anidadas (lista de dicts con `calificacion` y `nombre_revisor`).
- `construir_tabla_resenas`: carga la lista en un `pl.DataFrame`, usa `.explode("resenas").unnest("resenas")` para aplanar y deja las columnas en el orden pedido.
- `guardar_csv`: escribe `reviews.csv`. No devuelve nada.
- `promedio_calificacion_por_categoria`, `conteo_por_nivel`: calculos puros sobre el `DataFrame`.

### Expresiones clave

**JMESPath** (dentro de `extraer_productos_con_resenas`):

```
products[?stock < `50`].{id_producto: id, titulo: title, categoria: category, precio: price, resenas: reviews[*].{calificacion: rating, nombre_revisor: reviewerName}}
```

**Aplanado con Polars** (dentro de `construir_tabla_resenas`):

```python
pl.DataFrame(productos_con_resenas).explode("resenas").unnest("resenas").select(
    "id_producto", "titulo", "categoria", "precio", "calificacion", "nombre_revisor"
)
```

**Analisis Polars**:

- Promedio por categoria (descendente):

```python
resenas.group_by("categoria").agg(
    pl.col("calificacion").mean().alias("calificacion_promedio")
).sort("calificacion_promedio", descending=True)
```

- Conteo por nivel:

```python
resenas.with_columns(
    pl.when(pl.col("calificacion") < 3).then(pl.lit("baja"))
      .when(pl.col("calificacion") < 5).then(pl.lit("media"))
      .otherwise(pl.lit("alta"))
      .alias("nivel")
).group_by("nivel").agg(pl.len().alias("cantidad"))
```

## 5. Checklist y pruebas

### Paso 1 - Obtener productos
- [ ] `GET https://dummyjson.com/products?limit=0`
- [ ] Devolver `data["products"]`
- **Prueba:** `len(productos)` -> **194**.

### Paso 2 - Extraer con JMESPath
- [ ] Compilar y ejecutar la expresion JMESPath.
- [ ] Verificar claves renombradas a espanol.
- **Prueba:** `len(resultado)` -> **92**; primer item con `id_producto, titulo, categoria, precio, resenas` y `resenas[0]` con `calificacion, nombre_revisor`.

### Paso 3 - Construir tabla con Polars
- [ ] `pl.DataFrame(...).explode("resenas").unnest("resenas")`.
- [ ] `select` con el orden final de columnas.
- **Prueba:** `tabla.shape` -> **(276, 6)**; columnas en el orden `id_producto, titulo, categoria, precio, calificacion, nombre_revisor`; ninguna columna contiene listas.

### Paso 4 - Guardar CSV
- [ ] `tabla.write_csv("reviews.csv")`.
- **Prueba:** abrir `reviews.csv`; **276 filas + cabecera**; 6 columnas en el orden esperado.

### Paso 5 - Promedio por categoria (descendente)
- [ ] `group_by("categoria").agg(mean("calificacion"))`.
- [ ] `sort(..., descending=True)`.
- **Prueba:** una fila por categoria presente (**23**); primera fila con el promedio mas alto.

### Paso 6 - Conteo por nivel
- [ ] Asignar `nivel` con `when/then/otherwise`.
- [ ] `group_by("nivel").agg(pl.len())`.
- **Prueba:** la suma de las cantidades es **276**.

### Ejecucion
- [ ] `uv run examen` desde `C:\Users\maizh\ai-coding\examen`.
- **Criterios de exito:** `reviews.csv` con 276 filas y 6 columnas; dos tablas impresas con los resultados de cada analisis.

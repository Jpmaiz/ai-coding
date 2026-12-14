---
name: web-scraping
description: Obtiene y extrae datos de una URL; APIs JSON con requests y JMESPath, páginas HTML con requests y BeautifulSoup. Usar cuando haya que extraer datos de una fuente web.
---

# 1. Elegir la herramienta según la fuente

- **API JSON** → `requests` + `jmespath`. Es el caso más común (por ejemplo, dummyjson.com).
- **Página HTML** → `requests` + `BeautifulSoup`.
- Si el enunciado dice qué librería usar, usa esa.

# 2. Inspeccionar antes de programar

- Descarga la fuente una vez y revisa su estructura real: claves, anidamiento y nombres de campos.
- Cuenta los registros. En las APIs que paginan, compara `total` con `limit` (dummyjson: `?limit=0` trae todos).

# 3. Obtener los datos

```python
def obtener_json(url: str) -> dict:
    respuesta = requests.get(url)
    respuesta.raise_for_status()
    return respuesta.json()
```

- Devuelve el JSON **completo**: la expresión JMESPath parte de la raíz (`products[...]`). No extraigas una clave aquí para volver a envolverla después.

# 4. Extraer con JMESPath

- `jmespath.search(expresion, datos)` recibe un `dict` o `list` de Python, **nunca un string JSON** (con un string devuelve `None` sin avisar).
- Los números literales van entre backticks: `` [?totalProducts > `2`] ``
- Filtrar por largo: `` carts[?length(products) > `2`] ``
- Buscar texto en una lista: `recipes[?contains(join(' ', ingredients), 'rice')]`
- `==` y `contains` distinguen mayúsculas: escribir el valor exactamente como está en los datos (`'IT'`, no `'it'`).
- Elegir y renombrar campos en español, sin tildes ni ñ: `.{id_carro: id, total_carro: total}`
- Lista anidada: `productos: products[*].{id_producto: id, titulo_producto: title}` (usar `[*]`, como en el notebook del curso)
- JMESPath no hace aritmética: los cálculos (sumas, restas, promedios) van en Polars.
- La expresión va en una constante con nombre descriptivo, en varias líneas si es larga.
- Devuelve `list[dict]`. Si quedan listas anidadas, se aplanan en Polars con `explode` + `unnest`. ⚠️ `explode` **no se vio en clase** (`unnest` sí, en Datos Faltantes): usarlo solo si el enunciado pide una fila por cada elemento de una lista anidada, y declararlo en el plan para que el usuario lo apruebe.

# 5. Extraer de HTML con BeautifulSoup

- `BeautifulSoup(respuesta.text, "html.parser")`.
- Ubica el contenedor por su estructura (un encabezado o una clase) y después los elementos repetidos (`li`, `tr`, `div`).
- Una función por campo, una función que arme el `dict` de cada elemento y una list comprehension para la colección: `[extraer_datos(div) for div in divs]` (patrón de `web-scraping-bs4`).
- Convertir textos a número como en el notebook: `int(texto.replace(",", ""))` para "3,504"; `float(texto.split(" ")[0])` para "18.0 mpg".

# Reglas

- Funciones separadas: obtener los datos, extraer y (en HTML) convertir cada elemento.
- Sin `try/except` genéricos, `.get()` defensivos ni `print` de relleno.
- Valida al final: cantidad de registros y una muestra. Si la extracción devuelve `[]` o `None`, revisar la ortografía y las mayúsculas del filtro y de los campos antes de seguir (es una revisión al ejecutar, no código defensivo).

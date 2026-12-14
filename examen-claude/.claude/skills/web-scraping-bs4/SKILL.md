---
name: web-scraping-bs4
description: Perform HTML web scraping with `requests` and `BeautifulSoup` (`bs4`) strictly as taught in `01_10_web_scraping.ipynb` y `01_11_web_scraping_ejemplo.ipynb` (HTTP GET, `html.parser`, `find`, `find_all`, `select`, `select_one`, CSS selectors, `.text`, `.stripped_strings`, Tag attributes, and DOM navigation). Activate whenever extracting structured data from web pages or HTML documents.
---

# Web Scraping con `requests` y Beautiful Soup (`bs4`)

**Notebooks fuente:** `01_10_web_scraping.ipynb` y `01_11_web_scraping_ejemplo.ipynb`.  
**Restricción de examen:** Utilizar únicamente `requests`, `bs4.BeautifulSoup` con `"html.parser"` y los métodos documentados en esta skill. Evitar scraping si el sitio lo prohíbe explícitamente (`robots.txt`).
**Regla de estilo:** usar la solución más simple que resuelva el enunciado (no usar funciones avanzadas si basta una simple). Los ejemplos usan los nombres del notebook, a veces en inglés; en el código del examen, todos los nombres van en español y sin ñ ni tildes.

---

## 1. Flujo Base del Notebook

1. **Obtener HTML por HTTP:**
   ```python
   import requests

   respuesta: requests.Response = requests.get(URL)
   html = respuesta.text
   ```
   *(Para pruebas locales con archivos HTML, se puede levantar un servidor local con `python -m http.server`.)*
2. **Parsear HTML:**
   ```python
   from bs4 import BeautifulSoup

   pagina = BeautifulSoup(respuesta.text, "html.parser")
   ```
3. **Inspeccionar el DOM real primero:** explorar la estructura real de la página (etiquetas, `id`, `class`, jerarquía) antes de definir selectores. Nunca inventar selectores sin ver el HTML real.

---

## 2. Objetos y Duck Typing en Beautiful Soup

- `pagina` (`BeautifulSoup`) y `pagina.body` (`bs4.element.Tag`).
- **`bs4.element.ResultSet`** (retorno de `find_all` / `select`): gracias a *Duck Typing*, se comporta como una secuencia (`len(car_divs)`, `car_divs[0]`, `car_divs[-1]`, iteración con `for`).
- **`bs4.element.Tag`** (retorno de `find` / `select_one` / cada elemento de `ResultSet`): se comporta como diccionario para atributos (`div["class"]`, `div["id"]`).

---

## 3. Búsqueda de Etiquetas (`find` y `find_all`)

- **Todos los elementos coincidentes (`ResultSet`):**
  ```python
  car_divs = pagina.body.find_all(name="div", attrs={"class": "car_block"})
  ```
- **Primer elemento coincidente (`Tag` o `None`):**
  ```python
  primer_auto = pagina.body.find(name="div", attrs={"id": "car-1"})
  h2 = pagina.find("h2", class_="hds-listicle-heading", string="Sizes of Planets")
  ```
- **Búsqueda dentro de una etiqueta encontrada:**
  ```python
  span = div.find(name="span", attrs={"class": "car_name"})
  ```

---

## 4. Selectores CSS (`select` y `select_one`)

- `.select_one(selector)` -> primer `Tag` coincidente (análogo a `.find()`).
- `.select(selector)` -> `list[Tag]` con todos los coincidentes (análogo a `.find_all()`).

| Tipo de selector | Ejemplo del notebook |
|---|---|
| Por ID (`#`) | `pagina.select_one("#car-1")` |
| Por clase (`.`) | `pagina.select(".car_name")` |
| Etiqueta + clase | `pagina.select("div.car_block")` |
| Descendientes (espacio) | `pagina.select("div.car_block span")` |
| Atributos (`[]`) | `pagina.select("a[href]")`, `pagina.select_one('div[id="car-2"]')` |
| Hijos directos (`>`) | `pagina.select("div > p")` |

---

## 5. Navegación por el Árbol HTML

- **Hacia arriba:** `tag.find_parent()`
- **Hacia los lados (hermanos):**
  - `tag.find_next_sibling()`
  - `tag.find_previous_sibling()`
- **Lineal hacia adelante en el documento (NO solo descendientes):**
  - `tag.find_next("ul")` — busca la primera etiqueta que aparezca después en el código fuente HTML (diferencia clave frente a `.find()`, que solo busca dentro de los descendientes del nodo actual).

Ejemplo del notebook:
```python
def obtener_contenedor_planetas_principales(pagina: BeautifulSoup):
    h2_planetas = pagina.find(
        "h2",
        class_="hds-listicle-heading",
        string="Sizes of Planets",
    )
    return h2_planetas.find_next("ul")
```

---

## 6. Extracción de Texto y Limpieza

- `tag.text` -> retorna el texto sin etiquetas HTML.
- `tag.get_text(strip=True)` -> texto limpio sin espacios sobrantes.
- `tag.stripped_strings` -> generador de cadenas limpias dentro de la etiqueta (`list(div.stripped_strings)`).
- Extracción de fragmentos con `split` (patrón del notebook):
  ```python
  mpg = float(div.find("span", attrs={"class": "mpg"}).text.split(" ")[0])   # "18.0 mpg" -> 18.0
  peso = int(div.find("span", class_="weight").text.replace(",", ""))        # "3,504" -> 3504

  str_from = div.find("span", attrs={"class": "from"}).text                   # "(1970, USA)"
  anio, territorio = str_from.strip("()").split(",")
  anio = int(anio.strip())
  territorio = territorio.strip()
  ```

---

## 7. Patrón de diseño del notebook de ejemplo (`01_11`)

- **Una función por campo** que recibe el `div` del elemento: `extraer_nombre(div)`, `extraer_peso(div)`, `extraer_aceleracion(div)`. Son funciones cortas, pero cada una nombra un paso del problema.
- **Una función que arma el `dict`** de un elemento llamando a las funciones de campo (`extraer_datos(div) -> dict`).
- **List comprehension** para toda la colección: `[extraer_datos(div) for div in divs]` (enfoque funcional: evitar ciclos y condicionales).
- Si un dato no tiene su propia etiqueta, el notebook lo saca del texto con `re.findall(...)`.
- Niveles de abstracción: `main` (qué se hace) → funciones de colección → funciones de campo (cómo se hace). No mezclar niveles en la misma función.

---

## 8. Consideraciones Éticas y `robots.txt`

- `robots.txt` (en la raíz del sitio) indica a los rastreadores qué secciones no deben rastrearse y ayuda a controlar carga del servidor. Es una directriz ética/técnica, no un mecanismo de seguridad.
- No hacer scraping si está prohibido explícitamente ni introducir herramientas fuera del temario (como Selenium o Playwright).

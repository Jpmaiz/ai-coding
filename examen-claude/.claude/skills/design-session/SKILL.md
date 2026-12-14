---
name: design-session
description: Diseña top-down el plan para resolver un problema de extracción y análisis de datos antes de escribir código. Usar al inicio de cada problema.
disable-model-invocation: true
---

# Objetivo

Llegar rápido (el examen dura unos 15 minutos) a un plan claro, corto y aprobado por el usuario antes de escribir código.

# Proceso

1. **Lista de requisitos literal.** Copia del enunciado, sin interpretar:
   - Fuente (URL).
   - Nombre exacto del archivo de salida.
   - Campos exactos a extraer.
   - Filtro (por ejemplo, "más de dos productos" significa `> 2`, no `>= 2`).
   - Cada pregunta de análisis y el orden pedido (ascendente o descendente).
   - Librerías obligatorias.

2. **Investiga la fuente por tu cuenta** con un sub-agente. Nunca preguntes al usuario algo que puedas averiguar:
   - ¿Es JSON o HTML?
   - Estructura: claves, listas anidadas, nombres reales de los campos.
   - Cantidad de registros. Compara `total` con `limit` por si la API pagina: dummyjson devuelve 30 por defecto y con `?limit=0` trae todos.
   - En HTML: las etiquetas y clases exactas que contienen los datos.

3. **Detecta las ambigüedades y pregúntalas todas juntas en un solo mensaje**, cada una con una opción por defecto, para que el usuario responda de una vez. Por ejemplo:
   - "¿Más vendidos" es por cantidad o por dinero?
   - "¿Más descuentos" es en monto o en porcentaje?
   - ¿Un filtro de texto debe ignorar mayúsculas? ¿Qué cuenta como coincidencia?
   - ¿Usar la URL tal cual o traer todos los registros?

4. **Diseño top-down:**
   - Nivel 1, el qué: obtener datos → extraer → aplanar o transformar → guardar CSV → responder cada pregunta.
   - Nivel 2, el cómo: una función por responsabilidad, con nombre descriptivo en español y type hints.
   - El número de niveles de abstracción depende de la complejidad de la tarea (notebook `ai_coding`). Una función corta está bien si nombra un paso del problema (como `extraer_nombre` en el notebook de web scraping); no crear funciones que no agregan significado.

5. **Para cada parte del plan:**
   - Subpasos como checklist `- [ ]`.
   - Una prueba concreta (qué ejecutar o qué mirar).
   - Un criterio de éxito verificable (cantidad de filas, columnas sin listas, orden correcto).

6. **Escribe el plan en `PLAN.md`**, en la carpeta del código. Es el único archivo permitido además del archivo principal del examen (`PLAN.md` no es código). Máximo unas 60 líneas: sin repetir explicaciones. Muéstralo y espera la aprobación del usuario antes de implementar.

# Reglas de diseño (aplícalas desde el primer plan)

- **Estructura típica** (adaptar al problema):
  `obtener_json(url) -> dict` → `extraer_<entidad>(datos: dict) -> list[dict]` (JMESPath) → `construir_tabla_<entidad>(registros) -> pl.DataFrame` (aplanar) → `guardar_csv(tabla, ruta) -> None` → una función por pregunta de análisis → `main()`.
- **Sin ida y vuelta:** `obtener_json` devuelve el JSON completo y JMESPath trabaja directo sobre él. No extraer una clave para después volver a envolverla.
- **Renombrar a español en la expresión JMESPath** (`{id_producto: id, titulo: title}`), sin tildes ni ñ.
- **Aplanar listas anidadas con Polars** (`explode` + `unnest`), nunca con bucles de Python. ⚠️ `explode` **no se vio en clase** (`unnest` sí, en Datos Faltantes): usarlo solo si el enunciado pide una fila por cada elemento de una lista anidada, y declararlo en el plan para que el usuario lo apruebe.
- **Una función, una tarea:** nunca "construir y guardar" o "calcular e imprimir" en la misma función.
- **Solo lo que pide el enunciado:** no prometer orden, redondeo ni columnas extra. Si el enunciado no pide orden, no lo agregues.
- Sin librerías extra ni pasos que el enunciado no pida.
- **Solo lo visto en clase:** usar las funciones y métodos de las skills. Si el problema parece necesitar algo más, no improvisar: plantearlo como pregunta en el plan.
- El plan incluye las expresiones clave (la consulta JMESPath o los selectores HTML) para revisarlas antes de programar.

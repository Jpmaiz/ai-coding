---
name: revisar-examen
description: Revisa el código del examen generado por IA con el checklist del docente, decide qué corregir y qué rechazar, y prepara la defensa oral. Usar después del commit "Código generado por IA".
disable-model-invocation: true
---

# Cómo trabajar

- Revisa **directamente en esta conversación**: no lances subagentes ni tareas en segundo plano. El examen dura unos 15 minutos y la revisión debe tomar como máximo 2 o 3.
- Usa solo este checklist. No hagas una revisión genérica de "pull request".
- Responde en español, en tablas cortas.

# Proceso

1. Lee `src/examen/__init__.py` y `PLAN.md`.
2. Ejecuta `uv run examen` y compara el resultado con los criterios de éxito del plan.
3. Recorre el checklist de abajo, en orden (A → E).
4. **Antes de proponer algo defensivo** (nulos, listas vacías, campos ausentes), verifica en los datos reales si puede pasar. Si no pasa, no lo propongas.
5. Entrega **una sola tabla**:

| # | Línea | Problema | Criterio (A–E) | Corrección | ¿Aplicar? |
|---|---|---|---|---|---|

   En "¿Aplicar?" pon **Sí** o **No**, con el motivo en pocas palabras (por ejemplo: "No: defensivo, los datos siempre traen ese campo").
6. Espera la aprobación del usuario. Aplica solo lo aprobado, vuelve a ejecutar, verifica los criterios y haz commit "Código corregido".

# Checklist

## A. Cumple el requisito al pie de la letra
- [ ] Nombre exacto del archivo de salida.
- [ ] Todos los campos pedidos, ni más ni menos.
- [ ] Filtro correcto (`>` o `>=`; `is_between` incluye los dos extremos; mayúsculas en textos).
- [ ] Orden pedido (ascendente o descendente) y top N correcto. Sin orden ni redondeo que no se pidieron.
- [ ] **Desempate en rankings:** todo `sort(...).head(N)` tiene un segundo criterio de orden (nombre o id).
- [ ] Solo las librerías permitidas (nada de pandas).
- [ ] El CSV se abre bien (UTF-8) y los tipos del `schema` son los esperados (enteros como `Int64`, no `Float64`).
- [ ] No quedan archivos de ejercicios anteriores (CSV o planes viejos).

## B. Funciona y el resultado tiene sentido
- [ ] Se ejecuta sin errores.
- [ ] La cantidad de filas es razonable (¿la API pagina?).
- [ ] No hay columnas con listas o structs, ni `null` inesperados (falta aplanar).
- [ ] No hay doble conteo de campos del registro padre (falta `unique()`).
- [ ] El `filter` está en el lugar correcto: **antes** del `group_by` si la condición es por fila; **después** si es sobre el resultado del grupo.
- [ ] No aparecen columnas `list[...]` que no se pidieron (faltó `.sum()`, `.len()`…).
- [ ] Nulos en filtros: un `!=` sobre una columna con `null` elimina esas filas. ¿Debían quedar?
- [ ] Categorías con `when/then`: orden correcto de las condiciones (gana la primera que se cumple), textos con `pl.lit` y `otherwise` presente.

## C. Calidad (criterios del docente)
- [ ] Responsabilidad única: ninguna función hace varias tareas.
- [ ] Niveles de abstracción acordes a la complejidad: cada función nombra un paso del problema y no mezcla el *qué* con el *cómo*. No hay funciones que no agregan significado.
- [ ] Funciones cortas y simples: complejidad ciclomática por debajo de 7 (umbral del notebook de web scraping).
- [ ] Enfoque funcional: list comprehensions en vez de ciclos donde sea posible.
- [ ] Todo en español, también columnas y textos impresos. Atención a palabras en inglés escondidas: `likes`, `top`, `post`, `count`, `data`, `df`.
- [ ] Nombres sin tildes ni ñ.
- [ ] Nombres descriptivos (no `df`, `data`, `procesar`, `resultado`).
- [ ] Type hints de 3.12 precisos (`list[dict]` y no `list`; sin `from typing import List`).
- [ ] Las constantes se definen y se usan (sin rutas o URLs repetidas a mano).
- [ ] PEP 8 y list comprehensions donde corresponda.

## D. Basura típica de la IA
- [ ] `print` de relleno ("Iniciando proceso…").
- [ ] `try/except` genéricos que esconden errores.
- [ ] `.get()`, `if x is None` o `drop_nulls` innecesarios (programación defensiva).
- [ ] API vieja de Polars (`groupby`, `reverse=True`, `with_column`, `pl.count`).
- [ ] Sintaxis de otros lenguajes (`null`, `true`, `false`).
- [ ] Comentarios que repiten el código.
- [ ] **Algo que no se vio en clase** (criterio del docente: "si hay librerías o funciones desconocidas, refactorizar o pedir aclaraciones"): funciones, métodos o parámetros que no aparecen en las skills. Reemplazarlos por la forma de los notebooks. La única excepción es `explode`, y solo si el enunciado lo exige y estaba declarado en el plan.

## E. Simplificación
- [ ] **Ida y vuelta de datos:** algo que se desarma y se vuelve a armar (por ejemplo, extraer `["products"]` y después envolverlo en `{"products": ...}`).
- [ ] **Código para el entorno, no para el problema:** `sys.stdout.reconfigure`, cambios de codificación de la consola, rutas de esta PC.
- [ ] **Pasos redundantes:** un `select` que deja las columnas en el mismo orden, constantes que repiten lo que ya define la expresión JMESPath, conversiones de tipo innecesarias.
- [ ] **Bucles de Python** donde Polars lo resuelve con una expresión (`explode`, `unnest`, `when/then`).
- [ ] **Cálculos del análisis hechos en Python** (`min`, `max`, `sorted`, `lambda`, bucles) en vez de Polars: incumple "empleando Polars".
- [ ] **`with_columns` que reemplaza una columna original sin querer** (expresión sin `alias` sobre una columna que se necesita después).
- [ ] Nombres consistentes: la misma tabla se llama igual en todo el archivo.

# Al terminar

1. **Resumen para el docente** (3 o 4 líneas): qué se corrigió, qué se rechazó y por qué.
2. **Guía de defensa oral** (corta):
   - Trampas detectadas en el plan (paginación, filtros, datos anidados, doble conteo).
   - Flujo de los datos: fuente → extracción → transformación → CSV → cada respuesta.
   - Qué corregimos en la revisión y qué rechazamos por ser defensivo.
   - Las 3 preguntas más probables del docente, con una respuesta de una línea.

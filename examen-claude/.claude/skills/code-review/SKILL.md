---
name: code-review
description: Revisa el código generado por IA con los criterios del docente, propone correcciones y explica cada una. Usar después del commit "Código generado por IA".
disable-model-invocation: true
---

# Proceso

1. Ejecuta el código y anota los errores o resultados raros.
2. Revisa con el checklist de abajo, en orden. Sé exigente: un código que funciona igual puede tener problemas de calidad.
3. Entrega una tabla con: problema, línea, criterio que incumple y corrección propuesta.
4. Aplica las correcciones solo cuando el usuario las apruebe, y vuelve a ejecutar.

# Checklist

## A. Cumple el requisito al pie de la letra
- [ ] Nombre exacto del archivo de salida.
- [ ] Todos los campos pedidos, ni más ni menos.
- [ ] Filtro correcto (`>` o `>=`, mayúsculas en textos).
- [ ] Orden pedido (ascendente o descendente) y top N correcto. Sin orden ni redondeo que no se pidieron.
- [ ] Solo las librerías permitidas (nada de pandas).
- [ ] El CSV se abre bien (UTF-8) y los tipos del `schema` son los esperados (enteros como `Int64`, no `Float64`).

## B. Funciona y el resultado tiene sentido
- [ ] Se ejecuta sin errores.
- [ ] La cantidad de filas es razonable (¿la API pagina?).
- [ ] No hay columnas con listas o structs, ni `null` inesperados (falta aplanar).
- [ ] No hay doble conteo de campos del registro padre (falta `unique()`).

## C. Calidad (criterios del docente)
- [ ] Responsabilidad única: ninguna función hace varias tareas.
- [ ] Sin sobre-fragmentar: no hay funciones que solo envuelven una línea.
- [ ] Todo en español, también las columnas: sin mezclar idiomas en los nombres.
- [ ] Nombres sin tildes ni ñ.
- [ ] Nombres descriptivos (no `df`, `data`, `procesar`, `resultado`).
- [ ] Type hints de 3.12 precisos (`list[dict]` y no `list`; sin `from typing import List`).
- [ ] Las constantes se definen y se usan (sin rutas o URLs repetidas a mano).
- [ ] PEP 8 y list comprehensions donde corresponda.

## D. Basura típica de la IA
- [ ] `print` de relleno ("Iniciando proceso…").
- [ ] `try/except` genéricos que esconden errores.
- [ ] `.get()` o `if x is None` innecesarios.
- [ ] API vieja de Polars (`groupby`, `reverse=True`, `with_column`, `pl.count`).
- [ ] Sintaxis de otros lenguajes (`null`, `true`, `false`).
- [ ] Comentarios que repiten el código.
- [ ] Funciones o librerías que el usuario no conoce: explicarlas o simplificarlas.

## E. Simplificación (lo que más se escapa)
- [ ] **Ida y vuelta de datos:** algo que se desarma y se vuelve a armar (por ejemplo, extraer `["products"]` y después envolverlo en `{"products": ...}`).
- [ ] **Código para el entorno, no para el problema:** `sys.stdout.reconfigure`, cambios de codificación de la consola, rutas de esta PC. Va fuera del código.
- [ ] **Pasos redundantes:** un `select` que deja las columnas en el mismo orden, constantes que solo repiten lo que ya define la expresión JMESPath, conversiones de tipo innecesarias.
- [ ] **Bucles de Python** donde Polars lo resuelve con una expresión (`explode`, `unnest`, `when/then`).
- [ ] Nombres consistentes: la misma tabla se llama igual en todo el archivo.

# Al terminar

1. Resume en 3 o 4 líneas qué se corrigió y por qué, para explicárselo al docente.
2. **Guía de defensa oral** (corta):
   - Flujo de los datos: de la fuente al CSV y a cada respuesta.
   - Por qué se tomó cada decisión (paginación, aplanado, filtros, supuestos).
   - Las 3 preguntas más probables del docente sobre este código, con una respuesta de una línea.

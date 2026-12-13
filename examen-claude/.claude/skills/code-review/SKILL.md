---
name: code-review
description: Revisa el código generado por IA con los criterios del docente, propone correcciones y explica cada una. Usar después del commit "Código generado por IA".
disable-model-invocation: true
---

# Proceso

1. Ejecuta el código y anota los errores o resultados raros.
2. Revisa con el checklist de abajo, en orden.
3. Entrega una tabla con: problema, línea, criterio que incumple y corrección propuesta.
4. Aplica las correcciones solo cuando el usuario las apruebe, y vuelve a ejecutar.

# Checklist

## A. Cumple el requisito al pie de la letra
- [ ] Nombre exacto del archivo de salida.
- [ ] Todos los campos pedidos, ni más ni menos.
- [ ] Filtro correcto (`>` o `>=`, mayúsculas en textos).
- [ ] Orden pedido (ascendente o descendente) y top N correcto.
- [ ] Solo las librerías permitidas (nada de pandas).
- [ ] El CSV se abre bien (UTF-8) y los enteros no salen como `123.0`.

## B. Funciona y el resultado tiene sentido
- [ ] Se ejecuta sin errores.
- [ ] La cantidad de filas es razonable (¿la API pagina?).
- [ ] No hay columnas con listas o structs, ni `null` inesperados (falta aplanar).
- [ ] No hay doble conteo de campos del registro padre (falta `unique()`).

## C. Calidad (criterios del docente)
- [ ] Responsabilidad única: ninguna función hace varias tareas.
- [ ] Sin sobre-fragmentar: no hay funciones que solo envuelven una línea.
- [ ] Todo en español: sin mezclar idiomas en los nombres.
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

# Al terminar

Resume en 3 o 4 líneas qué se corrigió y por qué, para explicárselo al docente.

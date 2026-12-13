---
name: design-session
description: Diseña top-down el plan para resolver un problema de extracción y análisis de datos antes de escribir código. Usar al inicio de cada problema.
disable-model-invocation: true
---

# Objetivo

Llegar a un plan claro, detallado y aprobado por el usuario antes de escribir código.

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

3. **Detecta las ambigüedades y pregunta solo esas**, una a la vez, proponiendo una opción por defecto. Por ejemplo:
   - "¿Más vendidos" es por cantidad o por dinero?
   - "¿Más descuentos" es en monto o en porcentaje?
   - ¿Un filtro de texto debe ignorar mayúsculas? ¿Qué cuenta como coincidencia?
   - ¿Usar la URL tal cual o traer todos los registros?

4. **Diseño top-down:**
   - Nivel 1, el qué: obtener datos → extraer → aplanar o transformar → guardar CSV → responder cada pregunta.
   - Nivel 2, el cómo: una función por responsabilidad, con nombre descriptivo en español y type hints.
   - Los niveles de abstracción dependen de la complejidad: sin funciones triviales que solo envuelven una línea.

5. **Para cada parte del plan:**
   - Subpasos como checklist `- [ ]`.
   - Una prueba concreta (qué ejecutar o qué mirar).
   - Un criterio de éxito verificable (cantidad de filas, columnas sin listas, orden correcto).

6. **Escribe el plan en `PLAN.md`**, en la carpeta del código. Es el único archivo permitido además del archivo principal del examen (`PLAN.md` no es código). Muéstralo y espera la aprobación del usuario antes de implementar.

# Reglas

- Sin librerías extra ni pasos que el enunciado no pida.
- El plan incluye las expresiones clave (la consulta JMESPath o los selectores HTML) para revisarlas antes de programar.

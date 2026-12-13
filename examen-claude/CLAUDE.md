El código de este proyecto está en `..\examen`

# Development Guidelines

- Keep it simple. No over-engineering or unnecessary defensive programming.
- Identify root causes before fixing issues. Prove with evidence, then fix.
- Work incrementally with small steps. Validate each increment.
- Responde siempre en español.

# Flujo de trabajo: Plan → Ejecutar → Probar → Commit

1. Planificar con `/design-session` y esperar mi aprobación. Antes de crear el plan, si algo no queda claro o es ambiguo por falta de información mía, pregúntame lo que necesites en lugar de asumir. Si una fuente falla o devuelve campos ausentes, informarlo y preguntar; no inventar datos.
2. Implementar el plan aprobado.
3. Ejecutar con `uv run` y comprobar el resultado.
4. Commit: "Código generado por IA".
5. Revisar con `/code-review` y corregir.
6. Commit: "Código corregido".

# Alcance

- Usar solo las librerías que pida el enunciado (normalmente `requests`, `jmespath`, `beautifulsoup4` y `polars`). Nunca pandas.
- Hacer solo lo que pide el enunciado: nada de extras.
- Usar siempre el archivo principal como base y única fuente del examen: no crear archivos nuevos.
- No escribir README ni documentación salvo que el enunciado lo pida.
- Cumplir al pie de la letra los nombres de archivos, campos, filtros y orden.

# Criterios de calidad del docente

- Seguir PEP 8.
- Separar gradualmente el qué del cómo (diseño top-down).
- Type hints de Python 3.12 (`list[dict]`, `-> pl.DataFrame`) en las firmas, y en el cuerpo cuando mejoren la legibilidad.
- No mezclar español con inglés en el código: nombres en español.
- Principio de responsabilidad única: una función, una tarea.
- Es mejor un trabajo parcial que funcione que código que genera errores.

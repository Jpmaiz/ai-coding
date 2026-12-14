El código de este proyecto está en `..\examen`

# Development Guidelines

- Keep it simple. No over-engineering or unnecessary defensive programming.
- Identify root causes before fixing issues. Prove with evidence, then fix.
- Work incrementally with small steps. Validate each increment.
- Responde siempre en español.
- Llama a cada tarea "el problema" o "el enunciado". Las skills son herramientas generales para resolver problemas de datos en Python con lo visto en el curso; la carpeta `examen` es solo el nombre del proyecto.

# Estilo de código: imita la referencia

Antes de escribir código, lee `referencia/ejemplo_resenas.py` (en esta carpeta) e imita su **estilo**: tamaño de las funciones, nombres, type hints, constantes y un `main()` que se lee como el plan. No copies su lógica: cada problema es distinto.

Un solo estilo en todo el código y en todas las skills:
- Columnas nuevas con `.alias(...)`, envolviendo toda la expresión entre paréntesis (no `nombre=pl.col(...)`).
- Cadenas de Polars largas entre paréntesis, un método por línea.
- Rankings con desempate: `sort([criterio, nombre_o_id], descending=[True, False]).head(N)`.

# Mapa de skills

- **Proceso** (las llama el usuario): `/design-session` (plan) y `/revisar-codigo` (revisión).
- **Estrategia** (automáticas): `web-scraping` (cómo estructurar la extracción) y `polars-processing` (aplanar, doble conteo, recetas). Mandan sobre las demás.
- **Conocimiento del curso** (automáticas, consulta): `jmespath-json`, `web-scraping-bs4`, `regex-python`, `python-fundamentos-y-colecciones` y las `polars-*`. Sirven para la sintaxis exacta vista en clase.
- Si dos skills se contradicen, manda este `CLAUDE.md` y después las de estrategia. Usa siempre la solución más simple que resuelva el enunciado.

# Flujo de trabajo: Plan → Ejecutar → Probar → Commit

1. Planificar con `/design-session` y esperar mi aprobación. Antes de crear el plan, si algo no queda claro o es ambiguo por falta de información mía, pregúntame lo que necesites en lugar de asumir. Si una fuente falla o devuelve campos ausentes, informarlo y preguntar; no inventar datos.
2. Implementar el plan aprobado.
3. Ejecutar con `uv run examen` y comprobar los criterios de éxito del plan.
4. Commit: "Código generado por IA".
5. Revisar con `/revisar-codigo` y corregir.
6. Commit: "Código corregido".

# Alcance

- Usar solo las librerías que pida el enunciado (normalmente `requests`, `jmespath`, `beautifulsoup4` y `polars`). Nunca pandas.
- **Usar solo lo visto en los notebooks del curso:** las funciones, métodos y parámetros que documentan las skills. No traer soluciones de otras fuentes. Si el problema parece necesitar algo que no está en las skills, preguntarme antes: nada de improvisar. La única excepción documentada es `explode` (no visto en clase): solo si el enunciado pide una fila por cada elemento de una lista anidada, y declarándolo en el plan.
- Hacer solo lo que pide el enunciado: nada de extras (ni orden, redondeo o columnas que no se pidieron).
- Reparto de tareas: JMESPath (o BeautifulSoup) **extrae y renombra**; Polars **calcula y analiza**. Nada de cálculos con Python puro (`min`, `max`, `sorted`, `lambda`, bucles) sobre los registros.
- Usar siempre el archivo principal (`src/examen/__init__.py`) como base y única fuente del código: no crear archivos nuevos. El único archivo extra permitido es `PLAN.md`.
- No escribir README ni documentación salvo que el enunciado lo pida.
- Cumplir al pie de la letra los nombres de archivos, campos, filtros y orden.
- Nada de código para el entorno: no tocar la codificación de la consola (`sys.stdout.reconfigure`) ni usar rutas de esta PC. Si la consola de Windows no muestra bien las tablas, ejecutar con la variable de entorno `PYTHONUTF8=1`.

# Criterios de calidad del docente

- Seguir PEP 8.
- Separar gradualmente el qué del cómo (diseño top-down). El número de niveles de abstracción depende de la complejidad de la tarea.
- Funciones cortas: complejidad ciclomática por debajo de 7. Preferir el enfoque funcional (list comprehensions; evitar ciclos y condicionales).
- "Duplicación es mejor que la abstracción incorrecta": no abstraer código parecido antes de tiempo.
- Type hints de Python 3.12 (`list[dict]`, `-> pl.DataFrame`) en las firmas, y en el cuerpo cuando mejoren la legibilidad.
- No mezclar español con inglés en el código: nombres de funciones, variables **y columnas** en español (los campos se renombran en la expresión JMESPath).
- Nombres sin tildes ni ñ (`resenas`, `categoria`).
- Principio de responsabilidad única: una función, una tarea.
- Es mejor un trabajo parcial que funcione que código que genera errores.

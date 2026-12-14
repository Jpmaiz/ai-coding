# Plan: usuarios de dummyjson

## Requisitos literales

- Fuente: `https://dummyjson.com/users` (hay 208 usuarios en total; usar `?limit=0`).
- Archivo de salida: `usuarios.csv`.
- Campos a extraer (en ese orden): `id`, `firstName`, `lastName`, `age`, `gender`, `company.department`.
- Filtro: `age > 30` (estricto).
- Librerías: `requests`, `jmespath`, `polars`.
- Análisis con Polars:
  1. Ranking de los 5 departamentos con más usuarios (descendente).
  2. Cantidad de usuarios por rango de edad: `joven` (<40), `adulto` (>=40 y <55), `mayor` (>=55).
  3. Edad promedio por género, redondeada a 1 decimal.

## Expresión JMESPath (renombra a español, sin tildes)

```
users[?age > `30`].{
    id_usuario: id,
    nombre: firstName,
    apellido: lastName,
    edad: age,
    genero: gender,
    departamento: company.department
}
```

## Diseño top-down

Nivel 1 (`main`): obtener JSON → extraer usuarios → construir DataFrame → guardar CSV → imprimir tres análisis.

Nivel 2 (una función por tarea):
- `obtener_json(url) -> dict`
- `extraer_usuarios(datos: dict) -> list[dict]` (JMESPath)
- `construir_tabla_usuarios(usuarios: list[dict]) -> pl.DataFrame` (ya viene plano; no hace falta `explode`)
- `guardar_csv(tabla, ruta) -> None`
- `ranking_departamentos(tabla) -> pl.DataFrame` (top 5, descendente, desempate por departamento)
- `conteo_por_rango_edad(tabla) -> pl.DataFrame` (con `pl.when().then().otherwise()`)
- `edad_promedio_por_genero(tabla) -> pl.DataFrame` (columna `edad_promedio`, con `.round(1)`)
- `main()`

## Checklist y criterios de éxito

- [ ] `obtener_json` trae los 208 usuarios (`len(datos["users"]) == 208`).
- [ ] `extraer_usuarios` deja solo mayores de 30; ninguna edad `<= 30`.
- [ ] `usuarios.csv` existe, con columnas `id_usuario,nombre,apellido,edad,genero,departamento` (sin listas anidadas).
- [ ] `ranking_departamentos` devuelve 5 filas con columnas `departamento, cantidad`, orden descendente por `cantidad`.
- [ ] `conteo_por_rango_edad` devuelve 3 filas (`joven`, `adulto`, `mayor`) con columna `cantidad`; la suma iguala el total de filas del CSV.
- [ ] `edad_promedio_por_genero` devuelve una fila por género con la edad promedio redondeada a 1 decimal.

## Prueba

`uv run examen` imprime los tres resultados y deja `usuarios.csv` en la carpeta.

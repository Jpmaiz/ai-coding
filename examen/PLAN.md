# Plan del examen: posts con mas de 1000 vistas

## Requisitos literales

- Fuente: `https://dummyjson.com/posts` (JSON, 251 posts; usar `?limit=0` para traerlos todos).
- Salida: `posts.csv` con los campos: id del post, title, userId, likes, dislikes, views, y **cada tag del post** (una fila por tag).
- Filtro: posts con `views > 1000` (estricto).
- Analisis (Polars):
  1. Los **cinco** tags mas usados, descendente.
  2. Los **tres** usuarios que mas likes recibieron en total.
- Librerias: `requests`, `jmespath`, `polars`.

## Nota de doble conteo

El CSV se guarda explotado por tag (una fila por tag). Para el analisis 2 (likes por usuario) hay que **deduplicar por `id_post`** antes de agrupar, o los likes se contarian varias veces.

## Expresion JMESPath

```
posts[?views > `1000`].{
    id_post: id,
    titulo: title,
    id_usuario: userId,
    me_gusta: reactions.likes,
    no_me_gusta: reactions.dislikes,
    vistas: views,
    etiquetas: tags
}
```

## Diseno top-down

Nivel 1 (que):
obtener JSON -> extraer posts filtrados -> construir tabla aplanada -> guardar CSV -> responder pregunta 1 -> responder pregunta 2.

Nivel 2 (como), una funcion por responsabilidad:

- `obtener_json(url: str) -> dict`
- `extraer_posts_populares(datos: dict) -> list[dict]`  (JMESPath)
- `construir_tabla_posts(posts: list[dict]) -> pl.DataFrame`  (`.explode("etiquetas")` + rename a `etiqueta`)
- `guardar_csv(tabla: pl.DataFrame, ruta: str) -> None`
- `cinco_etiquetas_mas_usadas(tabla: pl.DataFrame) -> pl.DataFrame`
- `tres_usuarios_con_mas_me_gusta(tabla: pl.DataFrame) -> pl.DataFrame`  (dedup por `id_post` antes de agrupar)
- `main()` que se lee como el plan.

## Checklist por parte

- [ ] **Obtener datos**: `requests.get` con `?limit=0` y `timeout=10`. Prueba: `len(datos["posts"]) == 251`.
- [ ] **Extraer con JMESPath**: expresion unica, renombres en espanol. Prueba: `len(resultado) == 193` y cada dict trae `etiquetas` como lista.
- [ ] **Aplanar**: `pl.DataFrame(...).explode("etiquetas").rename({"etiquetas": "etiqueta"})`. Prueba: columna `etiqueta` es string, no lista; filas totales del CSV == 553 (suma de longitudes de `tags`).
- [ ] **Guardar CSV**: `tabla.write_csv("posts.csv")`. Prueba: abrir el archivo y confirmar columnas `id_post,titulo,id_usuario,me_gusta,no_me_gusta,vistas,etiqueta`.
- [ ] **Cinco etiquetas mas usadas**: `group_by("etiqueta").agg(pl.len()).sort(..., descending=True).head(5)`. Prueba: 5 filas, descendente.
- [ ] **Tres usuarios con mas me_gusta**: `.unique(subset=["id_post"]).group_by("id_usuario").agg(pl.col("me_gusta").sum()).sort(..., descending=True).head(3)`. Prueba: 3 filas, totales coherentes (no inflados por el explode).

## Criterios de exito

- `uv run examen` corre sin errores.
- `posts.csv` existe en el cwd, con las 7 columnas indicadas y una fila por (post, tag).
- `posts.csv` tiene 553 filas (193 posts unicos).
- Se imprimen las dos tablas pedidas, en el orden descendente.

import jmespath
import polars as pl
import requests

URL_POSTS: str = "https://dummyjson.com/posts?limit=0"
RUTA_CSV: str = "posts.csv"

EXPRESION_JMESPATH: str = """
posts[?views > `1000`].{
    id_post: id,
    titulo: title,
    id_usuario: userId,
    me_gusta: reactions.likes,
    no_me_gusta: reactions.dislikes,
    vistas: views,
    etiquetas: tags
}
"""


def obtener_json(url: str) -> dict:
    respuesta = requests.get(url, timeout=10)
    respuesta.raise_for_status()
    return respuesta.json()


def extraer_posts_populares(datos: dict) -> list[dict]:
    return jmespath.search(EXPRESION_JMESPATH, datos)


def construir_tabla_posts(posts: list[dict]) -> pl.DataFrame:
    return (
        pl.DataFrame(posts)
        .explode("etiquetas")
        .rename({"etiquetas": "etiqueta"})
    )


def guardar_csv(tabla: pl.DataFrame, ruta: str) -> None:
    tabla.write_csv(ruta)


def cinco_etiquetas_mas_usadas(tabla_posts: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_posts
        .group_by("etiqueta")
        .agg(pl.len().alias("cantidad"))
        .sort(["cantidad", "etiqueta"], descending=[True, False])
        .head(5)
    )


def tres_usuarios_con_mas_me_gusta(tabla_posts: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_posts
        .unique(subset=["id_post"])
        .group_by("id_usuario")
        .agg(pl.col("me_gusta").sum().alias("total_me_gusta"))
        .sort(["total_me_gusta", "id_usuario"], descending=[True, False])
        .head(3)
    )


def main() -> None:
    datos = obtener_json(URL_POSTS)
    posts_populares = extraer_posts_populares(datos)
    tabla_posts = construir_tabla_posts(posts_populares)
    guardar_csv(tabla_posts, RUTA_CSV)

    print("Cinco etiquetas mas usadas (descendente):")
    print(cinco_etiquetas_mas_usadas(tabla_posts))

    print("\nTres usuarios con mas me gusta:")
    print(tres_usuarios_con_mas_me_gusta(tabla_posts))

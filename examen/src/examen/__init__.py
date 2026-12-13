import sys

import jmespath
import polars as pl
import requests

URL_PRODUCTOS: str = "https://dummyjson.com/products?limit=0"
RUTA_CSV: str = "reviews.csv"

EXPRESION_JMESPATH: str = """
products[?stock < `50`].{
    id_producto: id,
    titulo: title,
    categoria: category,
    precio: price,
    resenas: reviews[*].{calificacion: rating, nombre_revisor: reviewerName}
}
"""

COLUMNAS_CSV: list[str] = [
    "id_producto",
    "titulo",
    "categoria",
    "precio",
    "calificacion",
    "nombre_revisor",
]


def obtener_productos(url: str) -> list[dict]:
    respuesta = requests.get(url)
    respuesta.raise_for_status()
    return respuesta.json()["products"]


def extraer_productos_con_resenas(productos: list[dict]) -> list[dict]:
    return jmespath.search(EXPRESION_JMESPATH, {"products": productos})


def construir_tabla_resenas(productos_con_resenas: list[dict]) -> pl.DataFrame:
    return (
        pl.DataFrame(productos_con_resenas)
        .explode("resenas")
        .unnest("resenas")
        .select(COLUMNAS_CSV)
    )


def guardar_csv(tabla: pl.DataFrame, ruta: str) -> None:
    tabla.write_csv(ruta)


def promedio_calificacion_por_categoria(resenas: pl.DataFrame) -> pl.DataFrame:
    return (
        resenas
        .group_by("categoria")
        .agg(pl.col("calificacion").mean().alias("calificacion_promedio"))
        .sort("calificacion_promedio", descending=True)
    )


def conteo_por_nivel(resenas: pl.DataFrame) -> pl.DataFrame:
    return (
        resenas
        .with_columns(
            pl.when(pl.col("calificacion") < 3).then(pl.lit("baja"))
              .when(pl.col("calificacion") < 5).then(pl.lit("media"))
              .otherwise(pl.lit("alta"))
              .alias("nivel")
        )
        .group_by("nivel")
        .agg(pl.len().alias("cantidad"))
    )


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    productos = obtener_productos(URL_PRODUCTOS)
    productos_con_resenas = extraer_productos_con_resenas(productos)
    tabla = construir_tabla_resenas(productos_con_resenas)
    guardar_csv(tabla, RUTA_CSV)

    print("Promedio de calificacion por categoria (descendente):")
    print(promedio_calificacion_por_categoria(tabla))

    print("\nCantidad de resenas por nivel:")
    print(conteo_por_nivel(tabla))

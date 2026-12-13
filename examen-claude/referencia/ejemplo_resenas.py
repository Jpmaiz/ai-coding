# Referencia de ESTILO (no de lógica).
# Problema: reseñas de productos con stock < 50 de https://dummyjson.com/products,
# exportadas a reviews.csv, más dos análisis con Polars.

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


def obtener_json(url: str) -> dict:
    respuesta = requests.get(url, timeout=10)
    respuesta.raise_for_status()
    return respuesta.json()


def extraer_productos_con_resenas(datos: dict) -> list[dict]:
    return jmespath.search(EXPRESION_JMESPATH, datos)


def construir_tabla_resenas(productos_con_resenas: list[dict]) -> pl.DataFrame:
    return (
        pl.DataFrame(productos_con_resenas)
        .explode("resenas")
        .unnest("resenas")
    )


def guardar_csv(tabla: pl.DataFrame, ruta: str) -> None:
    tabla.write_csv(ruta)


def promedio_calificacion_por_categoria(tabla_resenas: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_resenas
        .group_by("categoria")
        .agg(pl.col("calificacion").mean().alias("calificacion_promedio"))
        .sort("calificacion_promedio", descending=True)
    )


def conteo_por_nivel(tabla_resenas: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_resenas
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
    datos = obtener_json(URL_PRODUCTOS)
    productos_con_resenas = extraer_productos_con_resenas(datos)
    tabla_resenas = construir_tabla_resenas(productos_con_resenas)
    guardar_csv(tabla_resenas, RUTA_CSV)

    print("Promedio de calificacion por categoria (descendente):")
    print(promedio_calificacion_por_categoria(tabla_resenas))

    print("\nCantidad de resenas por nivel:")
    print(conteo_por_nivel(tabla_resenas))

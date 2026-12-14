import jmespath
import polars as pl
import requests

URL_USUARIOS: str = "https://dummyjson.com/users?limit=0"
RUTA_CSV: str = "usuarios.csv"

EXPRESION_JMESPATH: str = """
users[?age > `30`].{
    id_usuario: id,
    nombre: firstName,
    apellido: lastName,
    edad: age,
    genero: gender,
    departamento: company.department
}
"""


def obtener_json(url: str) -> dict:
    respuesta = requests.get(url)
    respuesta.raise_for_status()
    return respuesta.json()


def extraer_usuarios(datos: dict) -> list[dict]:
    return jmespath.search(EXPRESION_JMESPATH, datos)


def construir_tabla_usuarios(usuarios: list[dict]) -> pl.DataFrame:
    return pl.DataFrame(usuarios)


def guardar_csv(tabla: pl.DataFrame, ruta: str) -> None:
    tabla.write_csv(ruta)


def ranking_departamentos(tabla_usuarios: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_usuarios
        .group_by("departamento")
        .agg(pl.len().alias("cantidad"))
        .sort(["cantidad", "departamento"], descending=[True, False])
        .head(5)
    )


def conteo_por_rango_edad(tabla_usuarios: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_usuarios
        .with_columns(
            pl.when(pl.col("edad") < 40).then(pl.lit("joven"))
            .when(pl.col("edad") < 55).then(pl.lit("adulto"))
            .otherwise(pl.lit("mayor"))
            .alias("rango_edad")
        )
        .group_by("rango_edad")
        .agg(pl.len().alias("cantidad"))
    )


def edad_promedio_por_genero(tabla_usuarios: pl.DataFrame) -> pl.DataFrame:
    return (
        tabla_usuarios
        .group_by("genero")
        .agg(pl.col("edad").mean().round(1).alias("edad_promedio"))
    )


def main() -> None:
    datos = obtener_json(URL_USUARIOS)
    usuarios = extraer_usuarios(datos)
    tabla_usuarios = construir_tabla_usuarios(usuarios)
    guardar_csv(tabla_usuarios, RUTA_CSV)

    print("Ranking de los 5 departamentos con mas usuarios:")
    print(ranking_departamentos(tabla_usuarios))

    print("\nCantidad de usuarios por rango de edad:")
    print(conteo_por_rango_edad(tabla_usuarios))

    print("\nEdad promedio por genero:")
    print(edad_promedio_por_genero(tabla_usuarios))

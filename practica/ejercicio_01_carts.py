"""
EJERCICIO 1 - Revisión de código generado por IA

Enunciado (igual que la PEC02):
    Empleando JMESPath, extraer en un archivo `carts.csv` los siguientes datos:
    id del carro, total del carro, discountedTotal del carro, userId,
    id del producto, title del producto, price del producto, quantity del producto.
    De todos los carros de compra que tengan más de dos productos.

    Luego, empleando Polars, obtener:
    1. Un ranking de los productos más vendidos (descendente)
    2. Los tres usuarios que más descuentos recibieron

    Fuente: https://dummyjson.com/carts

Tu tarea: revisar este código con el checklist de code-review y
encontrar todos los problemas. Tiempo sugerido: 10 minutos.
"""

import requests
import jmespath
import polars as pl
from typing import List

URL_CARROS = "https://dummyjson.com/carts"


def fetch_data(url: str) -> dict:
    # Hacemos la petición HTTP a la URL
    print("Iniciando descarga de datos...")
    respuesta = requests.get(url)
    return respuesta.json()


def extraer_carros(data: dict) -> List:
    expresion = """
    carts[?length(products) >= `2`].{
        id_carro: id,
        total_carro: total,
        total_con_descuento: discountedTotal,
        id_usuario: userId,
        productos: products[].{
            id_producto: id,
            titulo_producto: title,
            precio_producto: price,
            cantidad_producto: quantity
        }
    }
    """
    carros = jmespath.search(expresion, data)
    if carros is None:
        return []
    return carros


def crear_tabla_y_guardar_csv(carros: list) -> pl.DataFrame:
    try:
        df = pl.DataFrame(carros)
        df = df.explode("productos").unnest("productos")
        df.write_csv("carritos.csv")
        return df
    except Exception as e:
        print(f"Error: {e}")


def obtener_ranking_productos(df: pl.DataFrame) -> pl.DataFrame:
    return (
        df.group_by("titulo_producto")
        .agg(pl.col("cantidad_producto").sum().alias("cantidad_vendida"))
        .sort("cantidad_vendida")
    )


def calcular_descuento(df: pl.DataFrame) -> pl.DataFrame:
    return df.with_columns(
        (pl.col("total_carro") - pl.col("total_con_descuento")).alias("descuento")
    )


def obtener_top_usuarios_descuento(df: pl.DataFrame) -> pl.DataFrame:
    return (
        df.groupby("id_usuario")
        .agg(pl.col("descuento").sum().alias("descuento_total"))
        .sort("descuento_total", reverse=True)
        .head(3)
    )


def main() -> None:
    datos = fetch_data("https://dummyjson.com/carts")
    carros = extraer_carros(datos)
    tabla = crear_tabla_y_guardar_csv(carros)
    print(obtener_ranking_productos(tabla))
    tabla_con_descuento = calcular_descuento(tabla)
    print(obtener_top_usuarios_descuento(tabla_con_descuento))
    print("Proceso terminado exitosamente!")


if __name__ == "__main__":
    main()

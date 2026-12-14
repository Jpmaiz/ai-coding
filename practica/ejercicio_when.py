import polars as pl

productos = pl.DataFrame(
    {
        "producto": ["A", "B", "C", "D", "E", "F"],
        "categoria": ["ropa", "ropa", "hogar", "hogar", "tech", "ropa"],
        "precio": [10, 30, 20, 20, 50, 40],
        "stock": [5, 2, 8, 1, 3, 7],
    }
)


def revisar(numero: int, tabla: pl.DataFrame | None, columna: str, esperado: list) -> None:
    if tabla is None:
        print(f"Ejercicio {numero}: pendiente")
        return
    obtenido = tabla[columna].to_list()
    marca = "OK" if obtenido == esperado else "REVISAR"
    print(f"Ejercicio {numero}: {marca} -> {obtenido}")


# ------------------------------------------------------------------
# EJEMPLO RESUELTO: mira como funciona antes de empezar
# ------------------------------------------------------------------
ejemplo = productos.with_columns(
    pl.when(pl.col("precio") < 25)
    .then(pl.lit("barato"))
    .otherwise(pl.lit("caro"))
    .alias("nivel")
)
print("EJEMPLO:")
print(ejemplo)

# ------------------------------------------------------------------
# EJERCICIOS: reemplaza cada None por tu codigo y ejecuta otra vez
# ------------------------------------------------------------------

# 1. Columna "nivel_stock": "bajo" si stock < 3, "medio" si stock < 6, "alto" el resto.
ejercicio_1 = None

# 2. Columna "tipo": "destacado" si es ropa Y tiene stock > 4; si no, "normal".
ejercicio_2 = None

# 3. Columna "precio_final": precio * 0.9 si la categoria es "tech"; si no, el mismo precio.
ejercicio_3 = None

# 4. Columna "linea": "basico" si la categoria es ropa u hogar (usa is_in); si no, "premium".
ejercicio_4 = None

# 5. Cantidad de productos por "nivel" (barato < 25, caro el resto).
#    Primero el when (with_columns), despues group_by + pl.len(), y ordena por "nivel".
ejercicio_5 = None

# 6. ENCUENTRA EL ERROR: este codigo deberia dar "caro" (>= 40), "medio" (>= 20)
#    y "barato" (el resto), pero "caro" nunca aparece. Corrigelo en ejercicio_6.
con_error = productos.with_columns(
    pl.when(pl.col("precio") >= 20)
    .then(pl.lit("medio"))
    .when(pl.col("precio") >= 40)
    .then(pl.lit("caro"))
    .otherwise(pl.lit("barato"))
    .alias("rango")
)
ejercicio_6 = None

print()
revisar(1, ejercicio_1, "nivel_stock", ["medio", "bajo", "alto", "bajo", "medio", "alto"])
revisar(2, ejercicio_2, "tipo", ["destacado", "normal", "normal", "normal", "normal", "destacado"])
revisar(3, ejercicio_3, "precio_final", [10.0, 30.0, 20.0, 20.0, 45.0, 40.0])
revisar(4, ejercicio_4, "linea", ["basico", "basico", "basico", "basico", "premium", "basico"])
revisar(5, ejercicio_5, "cantidad", [3, 3])
revisar(6, ejercicio_6, "rango", ["barato", "medio", "medio", "medio", "caro", "caro"])

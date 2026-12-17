
import os
import pandas as pd
import numpy as np

# ==========================================
# 1. CARGAR DATASET LIMPIO
# ==========================================

carpeta_proyecto = os.path.dirname(
    os.path.abspath(__file__)
)

ruta_csv = os.path.join(
    carpeta_proyecto,
    "retail_inventory_limpio.csv"
)

if not os.path.exists(ruta_csv):
    raise FileNotFoundError(
        "No existe retail_inventory_limpio.csv. "
        "Ejecuta primero analisis.py"
    )

df = pd.read_csv(
    ruta_csv,
    parse_dates=["date"]
)

print("Dataset cargado:", df.shape)


# ==========================================
# 2. DEFINIR VARIABLES DEL ANÁLISIS
# ==========================================

claves = [
    "store_id",
    "product_id"
]

fecha_maxima = df["date"].max()
fecha_minima = df["date"].min()

dias_periodo = (
    fecha_maxima - fecha_minima
).days + 1

print("\nPeriodo analizado:")
print("Desde:", fecha_minima)
print("Hasta:", fecha_maxima)
print("Días del periodo:", dias_periodo)


# ==========================================
# 3. VERIFICAR CONSISTENCIA DE CATEGORÍAS
# ==========================================

categorias_por_producto = (
    df.groupby(claves)["category"]
    .nunique()
)

categorias_inconsistentes = (
    categorias_por_producto > 1
)

print("\nProductos con categorías inconsistentes:")
print(categorias_inconsistentes.sum())


# ==========================================
# 4. OBTENER INVENTARIO ACTUAL
# ==========================================

# Ordenamos por fecha para obtener
# el último inventario registrado.

ultimo_registro = (
    df.sort_values("date")
    .groupby(claves)
    .tail(1)
)

inventario_actual = ultimo_registro[
    claves + [
        "date",
        "category",
        "inventory_level"
    ]
].copy()

inventario_actual = inventario_actual.rename(
    columns={
        "date": "fecha_ultimo_registro",
        "category": "categoria",
        "inventory_level": "inventario_actual"
    }
)


# ==========================================
# 5. CALCULAR VENTAS DE LOS ÚLTIMOS 30 DÍAS
# ==========================================

fecha_inicio_30d = (
    fecha_maxima - pd.Timedelta(days=29)
)

ultimos_30_dias = df[
    (df["date"] >= fecha_inicio_30d) &
    (df["date"] <= fecha_maxima)
].copy()

ventas_30d = (
    ultimos_30_dias
    .groupby(claves)
    .agg(
        ventas_ultimos_30_dias=(
            "units_sold",
            "sum"
        ),
        dias_observados_30d=(
            "date",
            "nunique"
        )
    )
    .reset_index()
)


# ==========================================
# 6. CALCULAR PROMEDIO DE VENTAS DIARIAS
# ==========================================

# Solo calculamos el promedio cuando
# existen los 30 días de observaciones.

ventas_30d["promedio_ventas_diarias"] = np.where(
    ventas_30d["dias_observados_30d"] == 30,
    ventas_30d["ventas_ultimos_30_dias"] / 30,
    np.nan
)


# ==========================================
# 7. CALCULAR DÍAS DE INVENTARIO
# ==========================================

indicadores = inventario_actual.merge(
    ventas_30d,
    on=claves,
    how="left",
    validate="one_to_one"
)

indicadores["dias_inventario"] = np.where(
    indicadores["promedio_ventas_diarias"] > 0,
    indicadores["inventario_actual"] /
    indicadores["promedio_ventas_diarias"],
    np.nan
)


# ==========================================
# 8. CLASIFICAR ESTADO DEL INVENTARIO
# ==========================================

condiciones = [
    indicadores["dias_observados_30d"].fillna(0) != 30,

    indicadores["promedio_ventas_diarias"] == 0,

    indicadores["dias_inventario"] < 3,

    indicadores["dias_inventario"].between(
        3,
        15,
        inclusive="both"
    ),

    indicadores["dias_inventario"] > 15
]

clasificaciones = [
    "Datos incompletos",
    "Sin ventas recientes",
    "Crítico",
    "Óptimo",
    "Sobrestock"
]

indicadores["alerta_stock"] = np.select(
    condiciones,
    clasificaciones,
    default="Revisar datos"
)


# ==========================================
# 9. CALCULAR ROTACIÓN DE INVENTARIO
# ==========================================

resumen_periodo = (
    df.groupby(claves)
    .agg(
        ventas_totales=(
            "units_sold",
            "sum"
        ),
        inventario_promedio=(
            "inventory_level",
            "mean"
        ),
        dias_con_registro_periodo=(
            "date",
            "nunique"
        )
    )
    .reset_index()
)

indicadores = indicadores.merge(
    resumen_periodo,
    on=claves,
    how="left",
    validate="one_to_one"
)

# Rotación anualizada en unidades.
# Es un indicador aproximado, no una rotación
# financiera calculada con costos.

indicadores["rotacion_unidades_anualizada"] = np.where(
    indicadores["inventario_promedio"] > 0,
    (
        indicadores["ventas_totales"] /
        indicadores["inventario_promedio"]
    ) * (365 / dias_periodo),
    np.nan
)


# ==========================================
# 10. AGREGAR VALIDACIÓN DE CATEGORÍAS
# ==========================================

inconsistencias = (
    categorias_inconsistentes
    .rename("categoria_inconsistente")
    .reset_index()
)

indicadores = indicadores.merge(
    inconsistencias,
    on=claves,
    how="left",
    validate="one_to_one"
)


# ==========================================
# 11. ORDENAR RESULTADOS
# ==========================================

indicadores = indicadores.sort_values(
    ["store_id", "product_id"]
)

columnas_resultado = [
    "store_id",
    "product_id",
    "categoria",
    "inventario_actual",
    "ventas_ultimos_30_dias",
    "dias_observados_30d",
    "promedio_ventas_diarias",
    "dias_inventario",
    "alerta_stock",
    "ventas_totales",
    "inventario_promedio",
    "rotacion_unidades_anualizada",
    "dias_con_registro_periodo",
    "categoria_inconsistente"
]

indicadores = indicadores[columnas_resultado]


# ==========================================
# 12. RESUMEN DE RESULTADOS
# ==========================================

print("\n" + "=" * 55)
print("RESUMEN DE INDICADORES DE INVENTARIO")
print("=" * 55)

print("\nClasificación del inventario:")
print(
    indicadores["alerta_stock"]
    .value_counts(dropna=False)
)

print("\nPrimeros 15 resultados:")
print(
    indicadores.head(15).to_string(index=False)
)


# ==========================================
# 13. EXPORTAR RESULTADOS
# ==========================================

ruta_salida = os.path.join(
    carpeta_proyecto,
    "indicadores_inventario.csv"
)

indicadores.to_csv(
    ruta_salida,
    index=False
)

print("\nArchivo de indicadores generado:")
print(ruta_salida)

print("\nAnálisis terminado.")

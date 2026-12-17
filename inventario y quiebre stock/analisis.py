
import os
import pandas as pd
import numpy as np

# ==========================================
# 1. UBICAR Y CARGAR EL ARCHIVO
# ==========================================

carpeta_datos = os.path.join(
    os.path.expanduser("~"),
    "Downloads",
    "retail_inventory"
)

archivos_csv = [
    f for f in os.listdir(carpeta_datos)
    if f.lower().endswith(".csv")
]

if not archivos_csv:
    raise FileNotFoundError(
        "No se encontró el CSV. Ejecuta primero ejercicio2_getFile.py"
    )

ruta_csv = os.path.join(carpeta_datos, archivos_csv[0])

df = pd.read_csv(ruta_csv)


# ==========================================
# 2. NORMALIZAR NOMBRES DE COLUMNAS
# ==========================================

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
    .str.replace("/", "_", regex=False)
)


# ==========================================
# 3. CONVERTIR FECHAS
# ==========================================

df["date"] = pd.to_datetime(
    df["date"],
    format="%Y-%m-%d",
    errors="coerce"
)


# ==========================================
# 4. CONVERTIR VARIABLES NUMÉRICAS
# ==========================================

columnas_numericas = [
    "inventory_level",
    "units_sold",
    "units_ordered",
    "price"
]

for columna in columnas_numericas:
    df[columna] = pd.to_numeric(
        df[columna],
        errors="coerce"
    )


# ==========================================
# 5. VERIFICAR REGISTROS DUPLICADOS
# ==========================================

print("\n" + "=" * 50)
print("VERIFICACIÓN DE REGISTROS DUPLICADOS")
print("=" * 50)

duplicados_completos = df.duplicated().sum()

print(
    "Filas completamente duplicadas:",
    duplicados_completos
)

duplicados_clave = df.duplicated(
    subset=["date", "store_id", "product_id"]
).sum()

print(
    "Duplicados por fecha, tienda y producto:",
    duplicados_clave
)

if duplicados_completos > 0 or duplicados_clave > 0:
    print("\nADVERTENCIA: Se encontraron posibles duplicados.")
else:
    print("\nValidación correcta: no se encontraron duplicados.")


# ==========================================
# 6. VERIFICAR VALORES NULOS
# ==========================================

print("\n" + "=" * 50)
print("VERIFICACIÓN DE VALORES NULOS")
print("=" * 50)

print(df.isnull().sum())


# ==========================================
# 7. INFORMACIÓN GENERAL
# ==========================================

print("\n" + "=" * 50)
print("RESUMEN DE PREPARACIÓN DE DATOS")
print("=" * 50)

print("Archivo:", archivos_csv[0])
print("Dimensiones:", df.shape)

print("\nPeriodo del dataset:")
print("Fecha inicial:", df["date"].min())
print("Fecha final:", df["date"].max())

print("\nEstadísticas generales:")
print(df[columnas_numericas].describe())


# ==========================================
# 8. EXPORTAR DATASET LIMPIO
# ==========================================

carpeta_proyecto = os.path.dirname(
    os.path.abspath(__file__)
)

ruta_salida = os.path.join(
    carpeta_proyecto,
    "retail_inventory_limpio.csv"
)

df.to_csv(
    ruta_salida,
    index=False,
    date_format="%Y-%m-%d"
)

print("\n" + "=" * 50)
print("EXPORTACIÓN DEL DATASET")
print("=" * 50)

print("Archivo exportado correctamente:")
print(ruta_salida)

print("Registros exportados:", len(df))
print("Columnas exportadas:", len(df.columns))

print("\nPreparación y exportación terminadas.")


import os
import pandas as pd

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
    raise FileNotFoundError("No se encontró el CSV.")

ruta_csv = os.path.join(carpeta_datos, archivos_csv[0])

df = pd.read_csv(ruta_csv)

# ==========================================
# 2. DIAGNÓSTICO DE FECHAS ORIGINALES
# ==========================================

print("\n1. FECHAS ORIGINALES")

print("Tipo:", df["Date"].dtype)
print("Nulos:", df["Date"].isna().sum())
print("Fechas únicas:", df["Date"].nunique())

# ==========================================
# 3. PRUEBAS DE CONVERSIÓN
# ==========================================

fechas_originales = df["Date"].copy()

fechas_automaticas = pd.to_datetime(
    fechas_originales,
    errors="coerce"
)

fechas_dayfirst = pd.to_datetime(
    fechas_originales,
    dayfirst=True,
    errors="coerce"
)

fechas_iso = pd.to_datetime(
    fechas_originales,
    format="%Y-%m-%d",
    errors="coerce"
)

print("\n2. COMPARACIÓN DE CONVERSIONES")

print("Automática:", fechas_automaticas.isna().sum())
print("dayfirst=True:", fechas_dayfirst.isna().sum())
print("Formato ISO:", fechas_iso.isna().sum())

# ==========================================
# 4. NORMALIZAR COLUMNAS Y FECHAS
# ==========================================

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
    .str.replace("/", "_", regex=False)
)

df["date"] = pd.to_datetime(
    df["date"],
    format="%Y-%m-%d",
    errors="coerce"
)

# ==========================================
# 5. DIAGNÓSTICO DE DUPLICADOS
# ==========================================

print("\n3. DUPLICADOS")

print("Filas completamente duplicadas:")
print(df.duplicated().sum())

duplicados_clave = df.duplicated(
    subset=["date", "store_id", "product_id"]
).sum()

print("Duplicados por fecha, tienda y producto:")
print(duplicados_clave)

combinaciones_unicas = df[
    ["date", "store_id", "product_id"]
].drop_duplicates()

print("Combinaciones únicas:", len(combinaciones_unicas))

# ==========================================
# 6. DIAGNÓSTICO DE NULOS
# ==========================================

print("\n4. VALORES NULOS")

resumen_nulos = pd.DataFrame({
    "valores_nulos": df.isnull().sum(),
    "porcentaje_nulos": (df.isnull().mean() * 100).round(2)
})

print(resumen_nulos)

# ==========================================
# 7. DIAGNÓSTICO NUMÉRICO
# ==========================================

print("\n5. VARIABLES NUMÉRICAS")

columnas_numericas = [
    "inventory_level",
    "units_sold",
    "units_ordered",
    "price"
]

for columna in columnas_numericas:

    valores = pd.to_numeric(
        df[columna],
        errors="coerce"
    )

    valores_invalidos = (
        valores.isna().sum() - df[columna].isna().sum()
    )

    print(f"{columna}: {valores_invalidos} valores no numéricos")

    df[columna] = valores

print("\nEstadísticas generales:")
print(df[columnas_numericas].describe())

print("\nDiagnóstico terminado.")

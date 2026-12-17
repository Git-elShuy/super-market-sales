import os
import kagglehub
import pandas as pd

# 1. Crear una subcarpeta limpia dentro de tu carpeta de Descargas
carpeta_destino = os.path.join(os.path.expanduser("~"), "Downloads", "retail_inventory")

# 2. Descargar el dataset en esa subcarpeta (force_download=True solo afecta a esa subcarpeta)
ruta_descarga = kagglehub.dataset_download(
    "anirudhchauhan/retail-store-inventory-forecasting-dataset",
    output_dir=carpeta_destino,
    force_download=True
)
print("Archivos descargados en:", ruta_descarga)

# 3. Buscar el archivo CSV descargado y cargarlo en Pandas
archivos_csv = [f for f in os.listdir(ruta_descarga) if f.endswith('.csv')]

if archivos_csv:
    ruta_csv = os.path.join(ruta_descarga, archivos_csv[0])
    df = pd.read_csv(ruta_csv)
    
    print(f"\nArchivo cargado con éxito: {archivos_csv[0]}")
    print("Columnas encontradas:", list(df.columns))
    print("\nPrimeros 5 registros:")
    print(df.head())
else:
    print("No se encontró ningún archivo CSV en la carpeta.")
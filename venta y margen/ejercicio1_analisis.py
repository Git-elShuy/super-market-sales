import os
import pandas as pd

# 1. Ubicar el archivo ya descargado en tu carpeta de Descargas
carpeta_datos = os.path.join(os.path.expanduser("~"), "Downloads", "supermarket_sales")
archivos_csv = [f for f in os.listdir(carpeta_datos) if f.endswith('.csv')]

if not archivos_csv:
    raise FileNotFoundError("No se encontró el CSV. Ejecuta primero main.py")

ruta_csv = os.path.join(carpeta_datos, archivos_csv[0])
df = pd.read_csv(ruta_csv)

# Estandarizar nombres de columnas (quitar espacios extra si los hay)
df.columns = df.columns.str.strip()

print("--- 1. INSPECCIÓN INICIAL ---")
print(f"Total de registros: {len(df)}")
print("Valores nulos por columna:\n", df.isnull().sum()[df.isnull().sum() > 0])

# 2. TRANSFORMACIONES OPERATIVAS (FECHAS Y HORARIOS PICO)
# Convertir fecha y hora para extraer patrones operativos
df['Date'] = pd.to_datetime(df['Date'])
df['Dia_Semana'] = df['Date'].dt.day_name()
df['Mes'] = df['Date'].dt.month_name()

# Extraer la hora del día (ej. '13:14' -> 13) para detectar horas pico en tienda
df['Hora'] = pd.to_datetime(df['Time'], format='mixed').dt.hour

# Crear turnos operativos (útil para asignación de personal en retail)
def asignar_turno(hora):
    if 6 <= hora < 14:
        return 'Matutino'
    elif 14 <= hora < 22:
        return 'Vespertino'
    else:
        return 'Nocturno'

df['Turno_Operativo'] = df['Hora'].apply(asignar_turno)

# 3. CÁLCULO DE KPIs FINANCIEROS Y OPERATIVOS
# Si el dataset tiene 'gross income' y 'Total', calculamos el % de margen real
if 'gross income' in df.columns and 'Total' in df.columns:
    df['Margen_Porcentaje'] = (df['gross income'] / df['Total']) * 100

# 4. RESÚMENES GERENCIALES (LO QUE PIDE UN GERENTE DE OPERACIONES)
print("\n--- 2. RESUMEN POR SUCURSAL (BRANCH) ---")
resumen_sucursal = df.groupby('Branch').agg(
    Total_Tickets=('Invoice ID', 'count'),
    Unidades_Vendidas=('Quantity', 'sum'),
    Venta_Total=('Total', 'sum'),
    Ticket_Promedio=('Total', 'mean'),
    Utilidad_Bruta=('gross income', 'sum')
).round(2)
print(resumen_sucursal)

print("\n--- 3. VENTAS POR TURNO OPERATIVO ---")
resumen_turno = df.groupby(['Branch', 'Turno_Operativo']).agg(
    Tickets=('Invoice ID', 'count'),
    Venta_Total=('Total', 'sum')
).round(2)
print(resumen_turno)

print("\n--- 4. TOP LÍNEAS DE PRODUCTO POR INGRESO ---")
resumen_producto = df.groupby('Product line').agg(
    Unidades=('Quantity', 'sum'),
    Venta_Total=('Total', 'sum'),
    Utilidad_Bruta=('gross income', 'sum')
).sort_values(by='Venta_Total', ascending=False).round(2)
print(resumen_producto)

# 5. EXPORTAR DATOS LIMPIOS PARA POWER BI
carpeta_proyecto = os.path.dirname(
    os.path.abspath(__file__)
)
ruta_salida_excel = os.path.join(carpeta_proyecto, "retail_operaciones_limpio.xlsx")

with pd.ExcelWriter(ruta_salida_excel, engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='Base_Ventas_Limpia', index=False)
    resumen_sucursal.to_excel(writer, sheet_name='KPI_Sucursales')
    resumen_producto.to_excel(writer, sheet_name='KPI_Productos')

print(f"\nArchivo Excel listo para Power BI generado en:\n{ruta_salida_excel}")
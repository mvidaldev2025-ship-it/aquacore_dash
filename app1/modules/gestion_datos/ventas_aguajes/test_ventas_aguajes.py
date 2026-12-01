# modules/gestion_datos/ventas_aguajes/test_ventas_aguajes.py

import os
import polars as pl
from modules.gestion_datos.ventas_aguajes.etl_ventas_aguajes import EtlVentasAguajes
from modules.gestion_datos.ventas_aguajes.procesador_ventas_aguajes import ProcesadorVentasAguajes

RUTA = r"F:\AGUAJES HXS\Aguajes 2026\AGUAJES-2026"

# Cargar todos los archivos Excel de la carpeta
etl = EtlVentasAguajes()
datos_crudos = {}

for archivo in os.listdir(RUTA):
    if not archivo.endswith(".xlsx") or archivo.startswith("~$"):
        continue
    ruta_completa = os.path.join(RUTA, archivo)
    df = etl.leer_archivo(ruta_completa)
    hoja = os.path.splitext(archivo)[0]
    datos_crudos[archivo] = {hoja: df}
    
for archivo, hojas in datos_crudos.items():
    for hoja, df in hojas.items():
        print(f"{archivo} - {hoja}")
        print(df.dtypes)

# Procesar
procesador = ProcesadorVentasAguajes(datos_crudos)
procesador.procesar()
df_final = procesador.consolidar()

#cambiarlo a pandas para verlo en el explorador
df_pandas = df_final.to_pandas()
datos_procesados = procesador.datos_procesados

df=df.to_pandas()

# Ver resultado
print(df_final)
print(df_final.dtypes)
print(f"Shape: {df_final.shape}")



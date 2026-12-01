import os
import fastexcel
import polars as pl
from modules.compras_k.logica.etl_compras_k import EtlComprasK
from modules.compras_k.logica.procesador_compras_k import ProcesadorComprasK
from modules.compras_k.logica.procesador2_compras_k import Procesador2ComprasK
from modules.compras_k.componentes.crud_proveedores.boton_guardar_bd_k.etl_db_proveedores_k import EtlDbProveedoresK

#RUTA = r"E:\PROYECTOS PYTHON\0PROYECTOS A USAR\Py_Kardex_Valorizado_NEW\Base_datos_kardex"

RUTA = r"E:\PROYECTOS PYTHON\0 PROYECTOS PY-PARA EXE\Galveilla_X1 - copia\assets\Datos-Kardex"

etl = EtlComprasK()
datos_crudos = {}

for archivo in os.listdir(RUTA):
    if not archivo.endswith(".xlsx") or archivo.startswith("~$"):
        continue
    ruta_completa = os.path.join(RUTA, archivo)
    reader = fastexcel.read_excel(ruta_completa)
    hojas = reader.sheet_names
    datos_crudos[archivo] = {hoja: ruta_completa for hoja in hojas}
    print(f"{archivo}: {hojas}")

# Procesador 1
procesador = ProcesadorComprasK(datos_crudos)
procesador.procesar()
df_final = procesador.consolidar()
print(f"Shape consolidado: {df_final.shape}")

#-Preparando la base de datos
etl_bd = EtlDbProveedoresK()
proveedores_db = {r["n_identificacion"]: r["nombre"] for r in etl_bd.obtener_todos()}
print(f"Proveedores en BD: {len(proveedores_db)}")


# Procesador 2
procesador2 = Procesador2ComprasK(df_final, proveedores_db)
procesador2.procesar()
df_final = procesador2.get_df()
#print(f"Shape final: {df_final2.shape}")

# Ver en Spyder
df_pandas = df_final.to_pandas()
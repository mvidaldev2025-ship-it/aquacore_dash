# modules/compras_k/componentes/carga_datos/boton_cargar_excel_k/orquestador_carga_mov_k.py
import base64
import io
import polars as pl

from modules.compras_k.logica.etl_compras_k import EtlComprasK
from modules.compras_k.logica.procesador2_compras_k import Procesador2ComprasK
from modules.compras_k.componentes.crud_proveedores.boton_guardar_bd_k.etl_db_proveedores_k import EtlDbProveedoresK


class OrquestadorCargaMovK:

    def __init__(self):
        self.etl = EtlComprasK()
        self.etl_bd = EtlDbProveedoresK()

    def ejecutar(self, seleccion: dict):
        datos_procesados = {}

        for nombre, info in seleccion.items():
            _, cs = info["content"].split(",")
            decoded = base64.b64decode(cs)
            bytes_io = io.BytesIO(decoded)

            datos_procesados[nombre] = {}

            for hoja in info["hojas"]:
                df_raw = pl.read_excel(
                    source=bytes_io,
                    sheet_name=hoja,
                    has_header=False,
                    engine="calamine"
                )
                meta = self.etl.extraer_metadatos(df_raw)
                n = self.etl.detectar_fila_encabezado(df_raw)
                df = self.etl.eliminar_filas(df_raw, n - 1)
                df = self.etl.establecer_encabezados(df)
                df = self.etl.limpiar_encabezados(df)
                print(f"=== [{nombre} / {hoja}] CRUDO (grid, antes de cualquier cast) ===")
                for col in ["E. CANTIDAD", "S. CANTIDAD", "SAL. CANTIDAD", "E. COSTO", "S. COSTO", "N. IDENTIFICACION"]:
                   if col in df.columns:
                       print(f"  {col} | dtype={df.schema[col]} | muestra={df[col].head(5).to_list()}")
                df = self.etl.agregar_columnas_meta(df, meta)
                datos_procesados[nombre][hoja] = {"df": df}
                bytes_io.seek(0)

        dfs = [
            datos["df"]
            for hojas in datos_procesados.values()
            for datos in hojas.values()
        ]
        df_consolidado = pl.concat(dfs, how="diagonal")

        proveedores_db = {
            r["n_identificacion"]: r["nombre"]
            for r in self.etl_bd.obtener_todos()
        }
        procesador2 = Procesador2ComprasK(df_consolidado, proveedores_db)
        procesador2.procesar()
        
        df_final = procesador2.get_df().to_pandas()
        print("COLUMNAS FINALES:", df_final.columns.tolist())
        return df_final
import polars as pl
from modules.compras_k.logica.etl_compras_k import EtlComprasK


class ProcesadorComprasK:

    def __init__(self, datos_crudos: dict):
        # datos_crudos = {nombre_archivo: {nombre_hoja: ruta_string}}
        self.datos_crudos = datos_crudos
        self.datos_procesados = {}
        self.df_final = None
        self.transformador = EtlComprasK()

    def procesar(self):
        for archivo, hojas in self.datos_crudos.items():
            self.datos_procesados[archivo] = {}
            for hoja, ruta in hojas.items():

                df = self.transformador.leer_hoja(ruta, hoja)
                meta = self.transformador.extraer_metadatos(df)
                n = self.transformador.detectar_fila_encabezado(df)
                df = self.transformador.eliminar_filas(df, n-1)
                df = self.transformador.establecer_encabezados(df)
                df = self.transformador.limpiar_encabezados(df)
                print(f"=== [{archivo} / {hoja}] CRUDO (test, antes de cualquier cast) ===")
                for col in ["E. CANTIDAD", "S. CANTIDAD", "SAL. CANTIDAD", "E. COSTO", "S. COSTO", "N. IDENTIFICACION"]:
                    if col in df.columns:
                        print(f"  {col} | dtype={df.schema[col]} | muestra={df[col].head(5).to_list()}")
                df = self.transformador.agregar_columnas_meta(df, meta)

                self.datos_procesados[archivo][hoja] = {"df": df}

        return self

    def consolidar(self) -> pl.DataFrame:
        dfs = [
            datos["df"]
            for hojas in self.datos_procesados.values()
            for datos in hojas.values()
        ]
        self.df_final = pl.concat(dfs, how="diagonal")
        return self.df_final
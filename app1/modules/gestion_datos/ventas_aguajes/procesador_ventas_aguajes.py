# modules/gestion_datos/ventas_aguajes/procesador_ventas_aguajes.py
import polars as pl
from modules.gestion_datos.ventas_aguajes.etl_ventas_aguajes import EtlVentasAguajes
import os

class ProcesadorVentasAguajes:

    def __init__(self, datos_crudos: dict):
        self.datos_crudos = datos_crudos
        self.datos_procesados = {}
        self.transformador = EtlVentasAguajes()

    def procesar(self):
        for archivo, hojas in self.datos_crudos.items():
            self.datos_procesados[archivo] = {}
            for hoja, df in hojas.items():
                # Extraer metadatos
                meta = self.transformador.extraer_metadatos(df)

                # ETL
                df = self.transformador.eliminar_filas(df, n_filas=1)
                df = self.transformador.establecer_encabezados(df)
                df = self.transformador.limpiar_tipos_object(df)
                df = self.transformador.agregar_columna_aguaje(df, meta["titulo"])
                df = self.transformador.limpiar_encabezados(df)
                df = self.transformador.eliminar_nulos(df, columna="FECHA")
                df = self.transformador.tipo_datos(df)
                df = self.transformador.normalizar_ref(df)
                df = self.transformador.estandarizar_ref(df)

                self.datos_procesados[archivo][hoja] = {
                    "df": df,
                    "meta": meta
                }

        return self.datos_procesados

    def consolidar(self):
        dfs = [
            datos["df"]
            for hojas in self.datos_procesados.values()
            for datos in hojas.values()
        ]
        self.df_final = pl.concat(dfs, how="diagonal")
        self.df_final = self.df_final.sort(["FECHA", "SECTOR", "# PISC"])
        return self.df_final
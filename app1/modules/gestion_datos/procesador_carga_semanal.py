import pandas as pd
from modules.gestion_datos.etl_carga_semanal import TransformadorCostos


class ProcesadorCostos:
    def __init__(self,datos_crudos:dict):
        self.datos_crudos=datos_crudos
        self.datos_procesados:dict={}
        self.transformador=TransformadorCostos()
        
    def procesador(self):
        for archivo, hojas, in self.datos_crudos.items():
            self.datos_procesados[archivo]={}
            for hoja, df in hojas.items():
              
                df = self.transformador.eliminar_filas_nan(df)
                df = self.transformador.eliminar_columnas_vacias(df)
                df = self.transformador.eliminar_filas_desde_valor(df,
                                    valor="Costo Balanceado (Lb)")
                
                df = self.transformador.transponer(df)
                df = self.transformador.limpiar_encabezados(df)
                
                
                self.datos_procesados[archivo][hoja]={
                    "df":df
                    }
        
        return self.datos_procesados
    
    def consolidar(self):
        dfs=[
            datos['df']
            for hojas in self.datos_procesados.values()
            for datos in hojas.values()
            ]
        self.df_final_costos=pd.concat(dfs,ignore_index=True)
        return self.df_final_costos
import pandas as pd
from modules.corridas.etl_corridas import TransformadorCorridas
from modules.corridas.diccionarios_corridas import dict_cambio_name_col,column_order


class ProcesadorCorridas:
    def __init__(self, datos_crudos:dict):
        self.datos_crudos=datos_crudos
        self.datos_procesados:dict={}
        self.transformador=TransformadorCorridas()
        
    def procesar(self):
        for archivo, hojas in self.datos_crudos.items():
            self.datos_procesados[archivo]={}
            for hoja, df in hojas.items():
             #===========================================================
             # la parte donde se pone los metodos llamados de la clase transformador
             #===========================================================
                empresa, f_desde, f_hasta= self.transformador.extraer_metadatos(df)
                
                df = self.transformador.filtrar_columnas(df, columnas=[0], modo="excluir")
                n = self.transformador.detectar_fila_encabezado(df)
                df = self.transformador.eliminar_filas(df, n_filas=n)
                df = self.transformador.establecer_encabezados(df)
                df = self.transformador.limpiar_encabezados(df)
                df = self.transformador.estandarizar_sectores(df, mapa = {"1HY": "HY1",
                                                                          "2HY": "HY2",
                                                                          })
                df = self.transformador.filtrar_fila_por_valor(df,
                                                               filtro_dict ={'CORRIDA':'TOTALES:'})
                df = self.transformador.limpiar_patron_texto(df,
                                                             columnas=['CORRIDA'],
                                                             patron=r'\.\d+',
                                                             reemplazo="")
                df = self.transformador.renombrar_duplicadas(df, nombre="BALANCEADO",
                                                             nuevo_nombre="COSTO BALANCEADO N",
                                                             ocurrence_target=1)
                df = self.transformador.renombrar_columnas(df,
                                                           dict_renombrar_col=dict_cambio_name_col)
                df = self.transformador.tipo_datos_columna(df,
                                 tipos_datos_col={
                                     "FECHA PESCA"     : "datetime",
                                     "FECHA DESDE"     : "datetime",
                                     "FECHA SIEMBRA"   : "datetime",
                                     "FECHA CORTE"     : "datetime",
                                     "HECTAREAJE"      : "float",
                                     "EDAD (EN PISCINA)": "int",
                                     "DIAS SECOS"      : "int",
                                     "EMPRESA":"str",
                                     "CENTRO DE PRODUCCION":"str",
                                     "CENTRO DE COSTO":"str",
                                     "CORRIDA":"str",
                                     "AGUAJE":"str",
                                     "OBSERVACIONES":"str",
                                     "CORRIDA ORIGEN":"str",
                                     "LABORATORIO":"str",
                                     "NAUPLIO":"str",
                                     "CODIGO LARVA":"str",
                                     "COSTO LIBRA DIRECTO":"float",
                                     "COSTO LIBRA":"float",
                                     "MARGEN ESPERADO":"float",
                                     "COSTO BALANCEADO (LB)":"float",
                                     
                                     },
                                default_type="float",
                                coerce=True)
                print(df.dtypes)
                
                df = self.transformador.aplicar_operacion_columna(df,
                                    columnas=["LIBRAS BALANCEADO"], operacion="*", valor=2.2)

                
                df = self.transformador.crear_columnas(df,
                                        columnas={
                                        "EMPRESA": empresa,
                                        "FECHA CORTE": f_hasta,
                                        "CODIGO LARVA": "",
                                                 }
                                        )
                df = self.transformador.orden_columnas(df, columnas=column_order, default=0)
                
                df = self.transformador.ordenar_filas(df,
                                        columnas=['CORRIDA','FECHA DESDE'], ascending=True)
                
                df = self.transformador.calcular_dias_piscina(df,
                    col_observaciones="OBSERVACIONES",col_fecha_pesca="FECHA PESCA",
                    col_fecha_siembra="FECHA SIEMBRA",col_fecha_corte="FECHA CORTE",
                    col_destino="EDAD (EN PISCINA)")
                
                self.datos_procesados[archivo][hoja]={
                    "df":df,
                    "empresa":empresa,
                    "f_desde":f_desde,
                    "f_hasta":f_hasta
                    }
        return self.datos_procesados
    
    def consolidar(self):
        dfs=[
            datos['df']
            for hojas in self.datos_procesados.values()
            for datos in hojas.values()
            ]
        self.df_final_corridas=pd.concat(dfs,ignore_index=True)
        return self.df_final_corridas
        









































# modules/corridas/logic/procesador_reporte_corridas.py
import pandas as pd
from modules.corridas.etl_reporte_corridas import EtlReporteCorridas
from modules.corridas.etl_corridas import TransformadorCorridas
from modules.corridas.diccionarios_corridas import lista_sumas


class ProcesadorReporteCorridas:
    def __init__(self, df):
        self.df = df.copy()
        self.df_dict = {}
        self.transformador = EtlReporteCorridas()
        self.etl_primario = TransformadorCorridas()

    def procesar(self):
        df_limpio = self.df.copy().astype(object)
        df = self.etl_primario.tipo_datos_columna(
            df_limpio,
            tipos_datos_col={
                "FECHA PESCA"          : "datetime",
                "FECHA DESDE"          : "datetime",
                "FECHA SIEMBRA"        : "datetime",
                "FECHA CORTE"          : "datetime",
                "HECTAREAJE"           : "int",
                "EDAD (EN PISCINA)"    : "int",
                "DIAS SECOS"           : "int",
                "EMPRESA"              : "str",
                "CENTRO DE PRODUCCION" : "str",
                "CENTRO DE COSTO"      : "str",
                "CORRIDA"              : "str",
                "AGUAJE"               : "str",
                "OBSERVACIONES"        : "str",
                "CORRIDA ORIGEN"       : "str",
                "LABORATORIO"          : "str",
                "NAUPLIO"              : "str",
                },
            default_type="float",
            coerce=True
            )
        print(df.dtypes)
        
        # Dividir por corridas
        self.df_dict = {
            f"C{corrida}": df_group.copy().reset_index(drop=True)
            for corrida, df_group in self.df.groupby("CORRIDA")
        }
        # Aplicar primer paso a cada df
        for corrida, df in self.df_dict.items():
            df = self.transformador.agregar_fila_vacia(df)
            df = self.transformador.rellenar_hacia_abajo(df,
                columnas=['EMPRESA','CENTRO DE PRODUCCION','CORRIDA',
                'LABORATORIO','NAUPLIO','FECHA CORTE'])
            df = self.transformador.agregar_texto_ultima_fila(df,
                      columna ="CENTRO DE COSTO",texto="Total Lote")
            df = self.transformador.rellenar_max_fecha_ultima_fila(df,
                      columnas=['FECHA PESCA'])
            df = self.transformador.rellenar_max_valor_ultima_fila(df,
                    columnas=['EDAD (EN LOTE)', 'EDAD (EN PISCINA)', 'LARVAS (INICIAL LOTE)'])

            df = self.transformador.calcular_dias_entre_fechas(df, 
                                        col_destino="EDAD (EN PISCINA)",
                                        col_fecha_inicio="FECHA SIEMBRA",
                                        col_fecha_pesca="FECHA PESCA",
                                        col_fecha_corte="FECHA CORTE",
                                        col_observacion="OBSERVACIONES",
                                        valor_pesca="PESCA")   
            df = self.transformador.rellenar_min_ultima_fila(df,
                        columnas=['FECHA DESDE','FECHA SIEMBRA'])
            df = self.transformador.colocar_observacion(df, 
                                    col_observacion="OBSERVACIONES",
                                    valor_pesca="PESCA",
                                    texto_liquidada="LIQUIDADA",
                                    texto_en_proceso="En Proceso") 
            df = self.transformador.sumar_columnas( df, columnas=lista_sumas)
            df = self.transformador.operar_multiples_columnas(df,
                            columna_nueva='LIBRAS BALANCEADO TOTAL',
                            columnas=['LIBRAS BALANCEADO','BALANCEADO TRANSFERIDO'],
                            operacion="+")
            df = self.transformador.operar_multiples_columnas(df,
                            columna_nueva='COSTO DIRECTO',
                            columnas=['LARVA','COSTO BALANCEADO','MANO OBRA',
                                      'INSUMOS'],
                            operacion="+")
            df = self.transformador.operar_multiples_columnas(df,
                            columna_nueva='OTROS COSTOS INDIRECTOS',
                            columnas=['SERVICIOS','SUELDO ADM','ENERGIA ELECTRICA','GASTOS NO DEDUCIBLES',
                                      'OTROS GASTOS','OTROS GTS. ADMINISTRATIVOS','OTROS',
                                      'INTERESES BANCARIOS','DEPRECIACIONES','ARRIENDO'],
                            operacion="+")
            df = self.transformador.operar_multiples_columnas(df,
                            columna_nueva='COSTO INDIRECTO',
                            columnas=['COMBUSTIBLE','MANT. Y REPARACIONES',	
                                      'SUMINISTRO Y MATERIALES','OTROS COSTOS INDIRECTOS'],
                            operacion="+")
            df = self.transformador.operar_multiples_columnas(df,
                            columna_nueva='COSTO TOTAL',
                            columnas=['COSTO INDIRECTO','COSTO DIRECTO',	
                                      ],
                            operacion="+")
            df = self.transformador.operar_multiples_columnas(df,
                            columna_nueva='RESULTADO ESPERADO',
                            columnas=['TOTAL VENTA (PESCA+PROYECTADA)','COSTO TOTAL',	
                                      ],
                            operacion="-")
            df = self.transformador. operar_columnas(df,
                  columna_nueva='COSTO BALANCEADO (LB)',
                  col_a='COSTO BALANCEADO', operacion='/',
                  col_b='LIBRAS BALANCEADO')
            
            df = self.transformador.formatear_fechas(df, 
                    columnas=["FECHA PESCA", "FECHA SIEMBRA", 
                              "FECHA CORTE", "FECHA DESDE"])


            self.df_dict[corrida] = df
            
        #-concatenar el dicionario para genrar el maestro
        self.df_maestro = pd.concat(
            list(self.df_dict.values()), ignore_index=True)
        # Transponer cada df del diccionario
        for corrida, df in self.df_dict.items():
            self.df_dict[corrida] = self.transformador.transponer(df)


        return self

    def get_dict(self):
        return self.df_dict
    
    def get_maestro(self):
        return self.df_maestro
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
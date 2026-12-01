# modules/compras_k/componentes/dashboard_reporte/boton_consultar/procesador_reporte_k.py
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.etl_reporte_k import EtlReporteK
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.armador_reporte_k import ArmadorReporteK

class ProcesadorReporteK:
    """Mueve la secuencia de pasos del EtlReporteK. Por ahora solo
    tenemos el paso de obtener/filtrar/limpiar -- mas adelante aqui
    se agrega group_by + pivot."""
    #-----------------------------------------------
    
    
    #-----------------------------------------------
    def __init__(self, etl: EtlReporteK = None):
        self.etl = etl or EtlReporteK()

    def procesar(self, fecha_desde, fecha_hasta, empresas,sectores=None):
        df = self.etl.obtener_todo()
        df = self.etl.filtrar_fechas(df, fecha_desde, fecha_hasta)
        df = self.etl.filtrar_empresas(df, empresas)
        df = self.etl.filtrar_sectores(df, sectores)
        df = self.etl.eliminar_filas_por_valor(df, "producto", "IMB/INVENTARIO EN TRANSITO 0%")
        COLUMNAS_REPORTE = ["empresa", "fecha", "mes", "ano", "mes_ano",
                            "categoria_compras", "categoria_reporte", "monto", "tipo_empresa",
                            "monto_neto","transaccion",
        
                            ]
        cols_disponibles = [c for c in COLUMNAS_REPORTE if c in df.columns]
        df = self.etl.seleccionar_columnas(df, cols_disponibles)

        df = self.etl.calcular_monto_neto(df)
        df = self.etl.limpiar_categorias(df)
        df = self.etl.agrupar(df)
        df = self.etl.pivotar(df)
        df = ArmadorReporteK(df).armar()
        print("columnas del df final:", df.columns)
        print("grupo_id en primera detalle:", next((r.get("grupo_id") for r in df.to_dicts() if r.get("tipo_fila") == "detalle"), "NO ENCONTRADO"))
        return df
    
    
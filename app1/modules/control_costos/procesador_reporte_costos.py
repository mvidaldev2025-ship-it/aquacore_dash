# modules/control_costos/procesador_reporte_costos.py
from modules.control_costos.etl_reporte_costos import EtlReporteCostos


class ProcesadorReporteCostos:

    def __init__(self, empresa=None, sector=None, fecha_corte=None):
        self.empresa = empresa
        self.sector = sector
        self.fecha_corte = fecha_corte
        self.etl = EtlReporteCostos()
        self.empresas = []
        self.sectores = []
        self.fechas_corte = []
        self.diccionario_corridas = {}

    def procesar(self):
        self.empresas = self.etl.obtener_empresas()
        if self.empresa:
            self.sectores = self.etl.obtener_sectores(self.empresa)
        if self.empresa and self.sector:
            self.fechas_corte = self.etl.obtener_fechas_corte(
                self.empresa, self.sector
            )
        if self.empresa and self.sector and self.fecha_corte:
            df = self.etl.consultar_registros(
                self.empresa, self.sector, self.fecha_corte
            )
            if not df.empty:
                diccionario = self.etl.dividir_por_corrida(df)
                self.diccionario_corridas = {
                    corrida: self.etl.transponer_corrida(df_corrida)
                    for corrida, df_corrida in diccionario.items()
                }
        return self
# modules/control_costos/procesador_consulta_costos.py
from modules.control_costos.etl_consulta_costos import EtlConsultaCostos


class ProcesadorConsultaCostos:

    def __init__(self, empresa=None, sector=None, fecha_corte=None):
        self.empresa = empresa
        self.sector = sector
        self.fecha_corte = fecha_corte
        self.etl = EtlConsultaCostos()
        self.empresas = []
        self.sectores = []
        self.fechas_corte = []
        self.df_resultado = None

    def procesar(self):
        self.empresas = self.etl.obtener_empresas()
        if self.empresa:
            self.sectores = self.etl.obtener_sectores(self.empresa)
        if self.empresa and self.sector:
            self.fechas_corte = self.etl.obtener_fechas_corte(self.empresa, self.sector)
        if self.empresa and self.sector and self.fecha_corte:
            self.df_resultado = self.etl.consultar_registros(
                self.empresa, self.sector, self.fecha_corte
            )
        return self
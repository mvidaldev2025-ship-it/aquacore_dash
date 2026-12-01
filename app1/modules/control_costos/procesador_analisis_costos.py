# modules/control_costos/procesador_analisis_costos.py
from modules.control_costos.etl_analisis_costos import EtlAnalisisCostos


class ProcesadorAnalisisCostos:

    def __init__(self, empresa=None, sector=None, fecha_corte=None,
                 corrida=None, piscina=None):
        self.empresa = empresa
        self.sector = sector
        self.fecha_corte = fecha_corte
        self.corrida = corrida
        self.piscina = piscina
        self.etl = EtlAnalisisCostos()
        self.empresas = []
        self.sectores = []
        self.fechas_corte = []
        self.corridas = []
        self.piscinas = []
        self.registro = {}
        self.estandares = {}

    def procesar(self):
        try:
            self.empresas = self.etl.obtener_empresas()
            print(f"[PROCESADOR ANALISIS] empresas: {self.empresas}")
        except Exception as e:
            print(f"[ERROR]: {str(e)}")
            import traceback
            traceback.print_exc()

        if self.empresa:
            self.sectores = self.etl.obtener_sectores(self.empresa)
        if self.empresa and self.sector:
            self.fechas_corte = self.etl.obtener_fechas_corte(
                self.empresa, self.sector
            )
        if self.empresa and self.sector and self.fecha_corte:
            self.corridas = self.etl.obtener_corridas(
                self.empresa, self.sector, self.fecha_corte
            )
        if self.empresa and self.sector and self.fecha_corte and self.corrida:
            self.piscinas = self.etl.obtener_piscinas(
                self.empresa, self.sector, self.fecha_corte, self.corrida
            )
        if all([self.empresa, self.sector, self.fecha_corte,
                self.corrida, self.piscina]):
            self.registro = self.etl.consultar_registro(
                self.empresa, self.sector, self.fecha_corte,
                self.corrida, self.piscina
            )
            self.estandares = self.etl.obtener_estandares(
                self.empresa, self.sector
            )
        return self
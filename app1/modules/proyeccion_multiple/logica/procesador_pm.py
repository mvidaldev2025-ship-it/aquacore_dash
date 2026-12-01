# modules/proyeccion_multiple/logica/procesador_pm.py
from modules.proyeccion_multiple.logica.etl_pm import EtlPm


class ProcesadorPm:

    def __init__(self):
        self.etl = EtlPm()

    def obtener_empresas(self):
        try:
            return self.etl.obtener_empresas()
        except Exception as e:
            print(f"[ProcesadorPm] Error obtener_empresas: {e}")
            return []

    def obtener_sectores(self, empresa: str):
        try:
            return self.etl.obtener_sectores(empresa)
        except Exception as e:
            print(f"[ProcesadorPm] Error obtener_sectores: {e}")
            return []

    def obtener_corridas_activas(self, empresa: str, sector: str, solo_activas: bool):
        try:
            return self.etl.obtener_corridas_activas(empresa, sector, solo_activas)
        except Exception as e:
            print(f"[ProcesadorPm] Error obtener_corridas_activas: {e}")
            return []

    def obtener_datos_actuales(self, empresa: str, sector: str, corridas: list):
        try:
            return self.etl.obtener_datos_actuales(empresa, sector, corridas)
        except Exception as e:
            print(f"[ProcesadorPm] Error obtener_datos_actuales: {e}")
            return []
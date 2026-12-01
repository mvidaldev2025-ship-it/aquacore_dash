# modules/gestion_datos/orquestador_precios_camaron.py
from modules.gestion_datos.procesador_precios_camaron import ProcesadorPreciosCamaron


class OrquestadorPreciosCamaron:

    def __init__(self):
        self.procesador = ProcesadorPreciosCamaron()

    def obtener_lotes(self):
        return self.procesador.obtener_lotes()

    def obtener_por_empacadora_fecha(self, empacadora: str, fecha: str):
        return self.procesador.obtener_por_empacadora_fecha(empacadora, fecha)

    def obtener_vigente_empacadora(self, empacadora: str):
        return self.procesador.obtener_vigente_empacadora(empacadora)

    def guardar_lote(self, empacadora: str, fecha: str, precios: list):
        return self.procesador.guardar_lote(empacadora, fecha, precios)

    def borrar_lote(self, empacadora: str, fecha: str):
        return self.procesador.borrar_lote(empacadora, fecha)
    def obtener_todos(self):
        return self.procesador.obtener_todos()
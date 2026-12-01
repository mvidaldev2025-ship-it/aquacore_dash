# modules/gestion_datos/orquestador_precio_balanceado.py
from modules.gestion_datos.procesador_precio_balanceado import ProcesadorPrecioBalanceado


class OrquestadorPrecioBalanceado:

    def __init__(self):
        self.procesador = ProcesadorPrecioBalanceado()

    def obtener_tabla(self):
        return self.procesador.obtener_todos()

    def obtener_vigente(self):
        return self.procesador.obtener_vigente()

    def obtener_para_editar(self, id: int):
        return self.procesador.obtener_por_id(id)

    def guardar(self, datos: dict, id: int = None):
        return self.procesador.guardar(datos, id)

    def borrar(self, id: int):
        return self.procesador.borrar(id)
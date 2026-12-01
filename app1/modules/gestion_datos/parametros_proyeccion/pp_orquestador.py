# modules/gestion_datos/parametros_proyeccion/pp_orquestador.py
from modules.gestion_datos.parametros_proyeccion.pp_procesador import PpProcesador


class PpOrquestador:

    def __init__(self):
        self.procesador = PpProcesador()

    def obtener_tabla(self):
        return self.procesador.obtener_todos()

    def obtener_para_editar(self, id: int):
        return self.procesador.obtener_por_id(id)

    def obtener_empresas(self):
        return self.procesador.obtener_empresas()

    def obtener_sectores(self, empresa: str):
        return self.procesador.obtener_sectores(empresa)

    def guardar(self, datos: dict, id: int = None):
        return self.procesador.guardar(datos, id)

    def borrar(self, id: int):
        return self.procesador.borrar(id)
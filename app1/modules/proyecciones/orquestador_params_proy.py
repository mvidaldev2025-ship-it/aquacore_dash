# modules/proyecciones/orquestador_params_proy.py
from modules.proyecciones.procesador_params_proy import ProcesadorParamsProy


class OrquestadorParamsProy:

    def __init__(self):
        self.procesador = ProcesadorParamsProy()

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
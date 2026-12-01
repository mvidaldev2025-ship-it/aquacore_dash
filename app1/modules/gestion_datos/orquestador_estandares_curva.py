# modules/gestion_datos/orquestador_estandares_curva.py
from modules.gestion_datos.procesador_estandares_curva import ProcesadorEstandardesCurva

class OrquestadorEstandardesCurva:

    def __init__(self):
        self.procesador = ProcesadorEstandardesCurva()

    def obtener_tabla(self):
        return self.procesador.obtener_todos()

    def obtener_vigente(self):
        return self.procesador.obtener_vigente()

    def obtener_vigente_empresa_sector(self, empresa: str, sector: str):
        return self.procesador.obtener_vigente_empresa_sector(empresa, sector)

    def obtener_para_editar(self, id: int):
        return self.procesador.obtener_por_id(id)

    def guardar(self, datos: dict, id: int = None):
        return self.procesador.guardar(datos, id)

    def borrar(self, id: int):
        return self.procesador.borrar(id)
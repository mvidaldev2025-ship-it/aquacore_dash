# modules/compras_k/componentes/crud_reglas_sector/boton_guardar_bd_rs/orquestador_reglas_sector_rs.py
from modules.compras_k.componentes.crud_reglas_sector.boton_guardar_bd_rs.procesador_reglas_sector import ProcesadorReglasSector


class OrquestadorReglasSectorRs:

    def __init__(self):
        self.procesador = ProcesadorReglasSector()

    def obtener_todos(self):
        return self.procesador.obtener_todos()

    def obtener_por_id(self, id: int):
        return self.procesador.obtener_por_id(id)

    def obtener_empresas_unicas(self):
        return self.procesador.obtener_empresas_unicas()

    def guardar(self, datos: list) -> str:
        return self.procesador.guardar(datos)

    def borrar(self, id: int):
        return self.procesador.borrar(id)
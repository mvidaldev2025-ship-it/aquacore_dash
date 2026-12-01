# modules/compras_k/componentes/crud_reglas_categoria/boton_guardar_bd_rc/orquestador_reglas_categoria_rc.py
from modules.compras_k.componentes.crud_reglas_categoria.boton_guardar_bd_rc.procesador_reglas_categoria_rc import ProcesadorReglasCategoriaRc


class OrquestadorReglasCategoriaRc:

    def __init__(self):
        self.procesador = ProcesadorReglasCategoriaRc()

    def obtener_todos(self):
        return self.procesador.obtener_todos()

    def guardar_una(self, id, datos: dict) -> str:
        return self.procesador.guardar_una(id, datos)

    def eliminar(self, ids: list) -> str:
        return self.procesador.eliminar(ids)

    def guardar_masivo(self, datos: list) -> str:
        return self.procesador.guardar_masivo(datos)
    
    def actualizar_tipo_empresa(self, empresa: str, tipo_empresa: str) -> str:
        return self.procesador.actualizar_tipo_empresa(empresa, tipo_empresa)
    
    
# AGREGAR en orquestador_reglas_categoria_rc.py
    def obtener_empresas_unicas(self):
        return self.procesador.obtener_empresas_unicas()
    
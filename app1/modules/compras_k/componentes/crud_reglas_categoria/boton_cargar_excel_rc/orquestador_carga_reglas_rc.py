# modules/compras_k/componentes/crud_reglas_categoria/boton_cargar_excel_rc/orquestador_carga_reglas_rc.py
from modules.compras_k.componentes.crud_reglas_categoria.boton_cargar_excel_rc.procesador_carga_reglas_rc import ProcesadorCargaReglasRc


class OrquestadorCargaReglasRc:

    def __init__(self):
        self.procesador = ProcesadorCargaReglasRc()

    def ejecutar(self, contents: str):
        return self.procesador.ejecutar(contents)
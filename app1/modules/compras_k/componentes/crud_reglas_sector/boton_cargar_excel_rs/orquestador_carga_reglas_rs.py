# modules/compras_k/componentes/crud_reglas_sector/boton_cargar_excel_rs/orquestador_carga_reglas_rs.py
from modules.compras_k.componentes.crud_reglas_sector.boton_cargar_excel_rs.procesador_carga_reglas_rs import ProcesadorCargaReglasRs
import polars as pl


class OrquestadorCargaReglasRs:

    def __init__(self):
        self.procesador = ProcesadorCargaReglasRs()

    def ejecutar(self, contents: str) -> pl.DataFrame:
        return self.procesador.ejecutar(contents)
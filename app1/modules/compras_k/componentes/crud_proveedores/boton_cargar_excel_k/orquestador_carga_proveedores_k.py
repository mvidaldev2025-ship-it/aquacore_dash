from modules.compras_k.componentes.crud_proveedores.boton_cargar_excel_k.procesador_carga_proveedores_k import ProcesadorCargaProveedoresK
import polars as pl


class OrquestadorCargaProveedoresK:

    def __init__(self):
        self.procesador = ProcesadorCargaProveedoresK()

    def ejecutar(self, contents: str) -> pl.DataFrame:
        return self.procesador.ejecutar(contents)
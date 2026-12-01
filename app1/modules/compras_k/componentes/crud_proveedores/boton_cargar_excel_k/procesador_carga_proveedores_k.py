from modules.compras_k.componentes.crud_proveedores.boton_cargar_excel_k.etl_carga_proveedores_k import EtlCargaProveedoresK
import polars as pl


class ProcesadorCargaProveedoresK:

    def __init__(self):
        self.etl = EtlCargaProveedoresK()

    def ejecutar(self, contents: str) -> pl.DataFrame:
        try:
            decoded = self.etl.decodificar(contents)
            df = self.etl.leer_excel(decoded)
            df = self.etl.establecer_encabezados(df)
            df = self.etl.limpiar(df)
            return df
        except Exception as e:
            print(f"[ProcesadorCargaProveedoresK] Error ejecutar: {e}")
            return None
# modules/compras_k/componentes/crud_reglas_categoria/boton_cargar_excel_rc/procesador_carga_reglas_rc.py
from modules.compras_k.componentes.crud_reglas_categoria.boton_cargar_excel_rc.etl_carga_reglas_rc import EtlCargaReglasRc


class ProcesadorCargaReglasRc:

    def __init__(self):
        self.etl = EtlCargaReglasRc()

    def ejecutar(self, contents: str):
        try:
            decoded = self.etl.decodificar(contents)
            df = self.etl.leer_excel(decoded)
            df = self.etl.limpiar(df)
            return df
        except Exception as e:
            print(f"[ProcesadorCargaReglasRc] Error ejecutar: {e}")
            return None
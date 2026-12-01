# modules/compras_k/componentes/crud_reglas_sector/boton_cargar_excel_rs/procesador_carga_reglas_rs.py
from modules.compras_k.componentes.crud_reglas_sector.boton_cargar_excel_rs.etl_carga_reglas_rs import EtlCargaReglasRs


class ProcesadorCargaReglasRs:

    def __init__(self):
        self.etl = EtlCargaReglasRs()

    def ejecutar(self, contents: str):
        try:
            decoded = self.etl.decodificar(contents)
            df      = self.etl.leer_excel(decoded)
            df      = self.etl.limpiar(df)
            return df
        except Exception as e:
            print(f"[ProcesadorCargaReglasRs] Error ejecutar: {e}")
            return None
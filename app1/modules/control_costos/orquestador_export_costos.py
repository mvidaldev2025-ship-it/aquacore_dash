# C:\Aquacore_Dash\app1\modules\control_costos\orquestador_export_costos.py
import pandas as pd
from modules.control_costos.exportador_costos import ExportadorCostos, MODO_SERVIDOR


class OrquestadorExportCostos:

    def __init__(self):
        self.exportador = ExportadorCostos()

    def ejecutar(self, editado_records=None, selected_ids=None, meta=None):
        if not editado_records:
            raise ValueError("No hay datos para exportar")

        df = pd.DataFrame(editado_records)
        df = df.drop(columns=["__row_id"], errors="ignore")

        return self.exportador.exportar(df)
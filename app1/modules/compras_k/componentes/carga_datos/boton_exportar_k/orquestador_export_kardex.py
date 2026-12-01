# modules/compras_k/componentes/carga_datos/boton_exportar_k/orquestador_export_kardex.py
import pandas as pd
from modules.compras_k.componentes.carga_datos.boton_exportar_k.exportador_kardex import ExportadorKardex, MODO_SERVIDOR


class OrquestadorExportKardex:

    def __init__(self):
        self.exportador = ExportadorKardex()

    def ejecutar(self, editado_records, selected_ids, meta):
        df = pd.DataFrame(editado_records)
        if selected_ids:
            selected_ids = [int(i) for i in selected_ids]
            df["__row_id"] = pd.to_numeric(df["__row_id"], errors="coerce")
            df = df[df["__row_id"].isin(selected_ids)]
        df = df.drop(columns=["__row_id", "__select__"], errors="ignore")
        return self.exportador.exportar(df)
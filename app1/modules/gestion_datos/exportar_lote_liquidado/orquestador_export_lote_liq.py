# modules/gestion_datos/exportar_lote_liquidado/orquestador_export_lote_liq.py
import os
import pandas as pd
from modules.gestion_datos.exportar_lote_liquidado.exportador_lote_liquidado import ExportadorLoteLiquidado, MODO_SERVIDOR
from modules.gestion_datos.exportar_lote_liquidado.procesador_lote_liq import ProcesadorLoteLiq
from modules.gestion_datos.exportar_lote_liquidado.procesador_disenio_lote_liq import ProcesadorDisenioLoteLiq


class OrquestadorExportLoteLiq:

    def __init__(self):
        self.exportador = ExportadorLoteLiquidado()

    def ejecutar(self, editado_records, selected_ids, meta):
        try:
            # 1. Construir df del grid
            df = pd.DataFrame(editado_records)
            if selected_ids:
                selected_ids = [int(i) for i in selected_ids]
                df["__row_id"] = pd.to_numeric(df["__row_id"], errors="coerce")
                df = df[df["__row_id"].isin(selected_ids)]
            df = df.drop(columns=["__row_id", "__select__"], errors="ignore")

            # 2. Procesar
            procesador = ProcesadorLoteLiq(df)
            procesador.procesar()
            df_final = procesador.get_df()

            # 3. Exportar
            ruta = self.exportador.exportar(df_final)

            # 4. Diseño
            ProcesadorDisenioLoteLiq(ruta).procesar()

            # 5. Entregar
            if MODO_SERVIDOR:
                with open(ruta, "rb") as f:
                    bytes_archivo = f.read()
                return {"bytes": bytes_archivo, "nombre": os.path.basename(ruta)}
            else:
                import xlwings as xw
                xw.Book(ruta)
                return ruta

        except Exception as e:
            import traceback
            traceback.print_exc()
            raise
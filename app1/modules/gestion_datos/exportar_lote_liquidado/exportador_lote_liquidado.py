# modules/gestion_datos/exportar_lote_liquidado/exportador_lote_liquidado.py
import os
import io
import pandas as pd
from datetime import datetime

MODO_SERVIDOR = True


class ExportadorLoteLiquidado:
    """
    MODO_SERVIDOR = False → guarda en C:\exportaciones_galveilla\Lotes_Liquidados
    MODO_SERVIDOR = True  → guarda en carpeta temporal para procesar y mandar al navegador
    """
    RUTA_SALIDA  = r"C:\exportaciones_galveilla\Lotes_Liquidados"
    RUTA_TEMP    = r"C:\exportaciones_galveilla\temp"

    def exportar(self, df, nombre_archivo="LotesLiquidados"):
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"{nombre_archivo}_{fecha}.xlsx"

        ruta = self.RUTA_TEMP if MODO_SERVIDOR else self.RUTA_SALIDA
        os.makedirs(ruta, exist_ok=True)
        ruta_completa = os.path.join(ruta, nombre)

        with pd.ExcelWriter(ruta_completa, engine="openpyxl") as writer:
            self._escribir_hoja(writer, df)

        return ruta_completa

    def _escribir_hoja(self, writer, df):
        df.to_excel(writer, sheet_name="Datos", index=False)
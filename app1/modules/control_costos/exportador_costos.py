# C:\Aquacore_Dash\app1\modules\control_costos\exportador_costos.py
import os
import io
import pandas as pd
from datetime import datetime

MODO_SERVIDOR = True

class ExportadorCostos:

    RUTA_TEMP = r"C:\exportaciones_galveilla\temp"

    def exportar(self, df, nombre_archivo="Control_Costos"):
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"{nombre_archivo}_{fecha}.xlsx"

        if MODO_SERVIDOR:
            os.makedirs(self.RUTA_TEMP, exist_ok=True)
            ruta = os.path.join(self.RUTA_TEMP, nombre)
            with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Costos")
            with open(ruta, "rb") as f:
                bytes_archivo = f.read()
            return {"bytes": bytes_archivo, "nombre": nombre}
        else:
            ruta = os.path.join(self.RUTA_TEMP, nombre)
            os.makedirs(self.RUTA_TEMP, exist_ok=True)
            with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Costos")
            return ruta
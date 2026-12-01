# modules/compras_k/componentes/carga_datos/boton_exportar_k/exportador_kardex.py
import os
import io
import pandas as pd
from datetime import datetime

MODO_SERVIDOR = False

class ExportadorKardex:
    RUTA_SALIDA = r"C:\exportaciones_galveilla\kardex"

    def exportar(self, df, nombre_archivo="Kardex"):
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"{nombre_archivo}_{fecha}.xlsx"

        if MODO_SERVIDOR:
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Kardex")
            buffer.seek(0)
            return {"bytes": buffer.read(), "nombre": nombre}
        else:
            os.makedirs(self.RUTA_SALIDA, exist_ok=True)
            ruta_completa = os.path.join(self.RUTA_SALIDA, nombre)
            with pd.ExcelWriter(ruta_completa, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Kardex")
            return ruta_completa
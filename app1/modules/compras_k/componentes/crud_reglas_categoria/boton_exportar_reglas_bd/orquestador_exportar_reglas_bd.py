import os
import io
import pandas as pd
from datetime import datetime
from modules.compras_k.componentes.crud_reglas_categoria.boton_guardar_bd_rc.orquestador_reglas_categoria_rc import OrquestadorReglasCategoriaRc

MODO_SERVIDOR = False
RUTA_SALIDA = r"C:\exportaciones_galveilla\kardex"


class OrquestadorExportarReglasBd:

    def __init__(self):
        self.orquestador_rc = OrquestadorReglasCategoriaRc()

    def ejecutar(self):
        records = self.orquestador_rc.obtener_todos()
        df = pd.DataFrame(records)
        df = df.drop(columns=["id"], errors="ignore")

        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"reglas_categoria_{fecha}.xlsx"

        if MODO_SERVIDOR:
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Reglas")
            buffer.seek(0)
            return {"bytes": buffer.read(), "nombre": nombre}
        else:
            os.makedirs(RUTA_SALIDA, exist_ok=True)
            ruta = os.path.join(RUTA_SALIDA, nombre)
            with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Reglas")
            return ruta
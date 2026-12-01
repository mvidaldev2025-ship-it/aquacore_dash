# modules/control_costos/orquestador_costos.py
import base64
import io
import pandas as pd
from modules.gestion_datos.procesador_carga_semanal import ProcesadorCostos


class OrquestadorCostos:

    def ejecutar(self, contents, hojas_seleccionadas):
        """
        Recibe contents base64 del dcc.Upload y hojas seleccionadas.
        Devuelve df final listo para el grid.
        """
        # Decodificar base64
        c = contents[0] if isinstance(contents, list) else contents
        _, content_string = c.split(",")
        decoded = base64.b64decode(content_string)

        # Leer hojas seleccionadas
        datos_crudos = {}
        nombre_archivo = "costos.xlsx"
        datos_crudos[nombre_archivo] = {}

        for hoja in hojas_seleccionadas:
            df = pd.read_excel(
                io.BytesIO(decoded),
                sheet_name=hoja,
                header=None,
                engine="openpyxl"
            )
            datos_crudos[nombre_archivo][hoja] = df

        # Procesar
        procesador = ProcesadorCostos(datos_crudos)
        procesador.procesador()
        procesador.consolidar()

        return procesador.df_final_costos
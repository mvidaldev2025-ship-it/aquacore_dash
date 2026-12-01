# modules/corridas/orquestador_etl_corridas.py
import base64
import io
import pandas as pd
import openpyxl
from modules.corridas.procesador_corridas import ProcesadorCorridas


class OrquestadorETLCorridas:
    
    def ejecutar(self, contents, hojas_seleccionadas):
        """
        Recibe contents base64 del dcc.Upload y hojas seleccionadas
        Devuelve df final listo para el grid
        """
        # Decodificar base64
        c = contents[0] if isinstance(contents, list) else contents
        _, content_string = c.split(",")
        decoded = base64.b64decode(content_string)
        
        # Leer hojas seleccionadas
        datos_crudos = {}
        nombre_archivo = "corridas.xlsx"
        datos_crudos[nombre_archivo] = {}
        
        for hoja in hojas_seleccionadas:
            df = pd.read_excel(
                io.BytesIO(decoded),
                sheet_name=hoja,
                header=None,
                dtype=str,
                engine="openpyxl"
            ).dropna(how="all").dropna(axis=1, how="all").reset_index(drop=True)
            datos_crudos[nombre_archivo][hoja] = df
        
        # Procesar
        procesador = ProcesadorCorridas(datos_crudos)
        procesador.procesar()
        procesador.consolidar()
        
        return procesador.df_final_corridas
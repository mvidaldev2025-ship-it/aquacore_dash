import base64
import io
import openpyxl
from modules.llenado.procesador_llenado import ProcesadorLlenado


# ================================================================
# Orquestador — recibe base64 de A y B, devuelve bytes de A modificado
# ================================================================
class OrquestadorLlenado:

    def ejecutar(self, contents_a, contents_b, hojas_a, hojas_b):
        """
        Parametros:
        -----------
        contents_a : str  — base64 del archivo A (plantilla destino)
        contents_b : str  — base64 del archivo B (reporte costos)
        hojas_a    : list — hojas seleccionadas de A
        hojas_b    : list — hojas seleccionadas de B

        Devuelve:
        ---------
        bytes del archivo A modificado listo para descarga
        """
        # Decodificar A
        _, content_a = contents_a.split(",")
        decoded_a = base64.b64decode(content_a)

        # Decodificar B
        _, content_b = contents_b.split(",")
        decoded_b = base64.b64decode(content_b)

        # Abrir workbooks
        wb_a = openpyxl.load_workbook(io.BytesIO(decoded_a), data_only=False)
        wb_b = openpyxl.load_workbook(io.BytesIO(decoded_b), data_only=True)

        # Procesar
        procesador = ProcesadorLlenado(
            wb_a=wb_a,
            wb_b=wb_b,
            hojas_a=hojas_a,
            hojas_b=hojas_b
        )
        hojas_procesadas, hojas_omitidas = procesador.procesar()

        # Guardar A modificado en memoria
        output = io.BytesIO()
        wb_a.save(output)
        output.seek(0)

        return output.getvalue(), hojas_procesadas, hojas_omitidas
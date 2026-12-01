# modules/corridas/logic/exportador_corridas.py
import os
import io
import pandas as pd
from datetime import datetime

# ============================================
# MODO: cambiar a True cuando uses ngrok/servidor
#       cambiar a False cuando uses IDE local
# ============================================
MODO_SERVIDOR = True


class ExportadorCorridas:
    """
    Exporta un diccionario de dataframes a Excel.
    Cada key del diccionario es una hoja.
    
    MODO_SERVIDOR = False → guarda en disco y abre el archivo (uso local/IDE)
    MODO_SERVIDOR = True  → retorna bytes para descarga por navegador (uso ngrok/servidor)
    """
    RUTA_SALIDA = r"C:\exportaciones_galveilla\corridas"
    RUTA_TEMP   = r"C:\exportaciones_galveilla\temp" 

    def exportar(self, diccionario_dfs, nombre_archivo="Corridas"):
        """
        Parámetros:
        -----------
        diccionario_dfs : dict
            {nombre_hoja: df} — cada key es una hoja en el Excel
        nombre_archivo : str
            Nombre base del archivo sin extension
        
        Retorna:
        --------
        MODO_SERVIDOR=False → str  (ruta del archivo guardado)
        MODO_SERVIDOR=True  → dict {"bytes": bytes, "nombre": str}
        """
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"{nombre_archivo}_{fecha}.xlsx"

        if MODO_SERVIDOR:
            # --- MODO SERVIDOR: retorna bytes para descarga por navegador ---
            os.makedirs(self.RUTA_TEMP, exist_ok=True)
            ruta_completa = os.path.join(self.RUTA_TEMP, nombre)
            with pd.ExcelWriter(ruta_completa, engine="openpyxl") as writer:
                self._escribir_hojas(writer, diccionario_dfs)
            return ruta_completa

        else:
            # --- MODO LOCAL: guarda en disco y abre el archivo ---
            os.makedirs(self.RUTA_SALIDA, exist_ok=True)
            ruta_completa = os.path.join(self.RUTA_SALIDA, nombre)
            with pd.ExcelWriter(ruta_completa, engine="openpyxl") as writer:
                self._escribir_hojas(writer, diccionario_dfs)

            return ruta_completa

    def _escribir_hojas(self, writer, diccionario_dfs):
        """Escribe las hojas en el ExcelWriter."""
        for nombre_hoja, df in diccionario_dfs.items():
            if nombre_hoja in ["DATOS", "MAESTRO"]:
                df.to_excel(writer, sheet_name=str(nombre_hoja), index=False)
            else:
                df.to_excel(writer, sheet_name=str(nombre_hoja),
                            index=True, header=False)
                ws = writer.sheets[str(nombre_hoja)]
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.font:
                            cell.font = cell.font.copy(bold=False)











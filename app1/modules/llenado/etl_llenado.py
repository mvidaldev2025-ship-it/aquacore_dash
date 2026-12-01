import openpyxl
from openpyxl.styles import numbers
import datetime

# ================================================================
# Clase con las herramientas atomicas que van al procesador
# ================================================================
class TransformadorLlenado:

    RANGOS_FILAS = [
        (1, 13),  #Rango 1
        (15, 15), #Rango 2
        (36, 36), #Rango 3
        (45, 48), #Rango 4
        (50, 63), #Rango 5
    ]

    def obtener_penultima_columna_llenada(self, ws):
        """
        Recorre la fila desde la derecha hasta encontrar la ultima celda
        con valor, y devuelve el indice de la penultima columna llenada.
        """
        for col in range(min(ws.max_column, 500), 1, -1):
            if ws.cell(row=3, column=col).value == "Total Lote":
                return col - 1
        return 2



    def index_to_column_letter(self, index):
        """
        Convierte un indice numerico de columna a letra Excel.
        Ej: 1 -> A, 26 -> Z, 27 -> AA
        """
        letter = ""
        while index > 0:
            index, remainder = divmod(index - 1, 26)
            letter = chr(65 + remainder) + letter
        return letter

    def copiar_rango(self, ws_origen, ws_destino, inicio_fila, fin_fila, col_inicio, col_fin):
        for fila in range(inicio_fila, fin_fila + 1):
            for col in range(col_inicio, col_fin + 1):
                celda_origen = ws_origen.cell(row=fila, column=col)
                celda_destino = ws_destino.cell(row=fila, column=col)
                valor = celda_origen.value
            
            # Si es string con formato de fecha convertir a datetime
                if isinstance(valor, str):
                    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%m/%d/%Y"):
                        try:
                            valor = datetime.datetime.strptime(valor, fmt)
                            break
                        except ValueError:
                            continue
            
                celda_destino.value = valor
            
                # Si es datetime aplicar formato de fecha
                if isinstance(valor, datetime.datetime):
                    celda_destino.number_format = 'DD/MM/YYYY'
import openpyxl
from modules.llenado.etl_llenado import TransformadorLlenado


# ================================================================
# Procesador — llama el transformador hoja por hoja
# ================================================================
class ProcesadorLlenado:

    def __init__(self, wb_a, wb_b, hojas_a, hojas_b):
        self.wb_a = wb_a
        self.wb_b = wb_b
        self.hojas_a = hojas_a
        self.hojas_b = hojas_b
        self.transformador = TransformadorLlenado()

    def procesar(self):
        """
        Por cada hoja de B que tambien exista en A,
        copia los rangos fijos de filas detectando
        dinamicamente hasta que columna llegar.
        """
        hojas_procesadas = []
        hojas_omitidas = []

        for hoja_b in self.hojas_b:
            if hoja_b not in self.hojas_a:
                hojas_omitidas.append(hoja_b)
                continue

            ws_b = self.wb_b[hoja_b]
            ws_a = self.wb_a[hoja_b]
            print(f"=== Hoja: {hoja_b} ===")
            for col in range(1, ws_a.max_column + 1):
                val = ws_a.cell(row=3, column=col).value
                print(f"  col {col}: {repr(val)}")
            
            # Calcular rango de columnas una sola vez por hoja
            col_inicio = 2  # siempre desde B
            col_fin = self.transformador.obtener_penultima_columna_llenada(ws_b)
            
            # Construir rangos completos (filas x columnas) para esta hoja
            rangos = [
                (inicio_fila, fin_fila, col_inicio, col_fin)
                for inicio_fila, fin_fila in self.transformador.RANGOS_FILAS
                ]

            for inicio_fila, fin_fila, col_desde, col_hasta in rangos:
                self.transformador.copiar_rango(
                    ws_origen=ws_b,
                    ws_destino=ws_a,
                    inicio_fila=inicio_fila,
                    fin_fila=fin_fila,
                    col_inicio=col_desde,
                    col_fin=col_hasta
                )
            hojas_procesadas.append(hoja_b)


        return hojas_procesadas, hojas_omitidas
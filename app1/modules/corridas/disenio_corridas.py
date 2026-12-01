# modules/corridas/logic/disenio_corridas.py
from openpyxl import load_workbook
from openpyxl.styles import Alignment, PatternFill, Font, Border, Side
from openpyxl.utils import get_column_letter, column_index_from_string


class DisenioExcelCorridas:
    """
    Aplica diseño al Excel exportado de corridas.
    Métodos encadenables — cada uno retorna self.
    """
    def __init__(self, ruta):
        self.ruta = ruta
        self.wb = None

    def cargar(self):
        """Carga el workbook desde la ruta."""
        self.wb = load_workbook(self.ruta)
        return self
    
    def ocultar_cuadricula(self):
        """
        Ocultar la cuadricula en todas las hojas del excel
        """
        for sheet_name in self.wb.sheetnames:
            ws=self.wb[sheet_name]
            ws.sheet_view.showGridLines=False
        return self
    
    def alinear_primera_columna(self):
        """Alinea a la izquierda toda la primera columna."""
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            for row in ws.iter_rows(min_col=1, max_col=1):
                for cell in row:
                    cell.alignment = Alignment(horizontal='left')
        return self
    
    def ajustar_ancho_columnas(self):
        """Ajusta el ancho de cada columna según su contenido."""
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            for col in ws.columns:
                max_length = 0
                col_letter = col[0].column_letter
                for cell in col:
                    try:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass
                ws.column_dimensions[col_letter].width = max_length + 2
        return self
    
    def colorear_encabezado(self, color_hex="FFF2CC"):
        """
        Colorea la primera fila de todas las hojas.
        color_hex: color en hexadecimal sin # — default amarillo claro
        """
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            fill = PatternFill(start_color=color_hex, 
                               end_color=color_hex, 
                               fill_type="solid")
            for cell in ws[1]:
                cell.fill = fill
        return self
    def aplicar_bordes(self):
        """Aplica bordes finos a todas las celdas con datos."""
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            
            # Encontrar última fila con datos
            ultima_fila = ws.max_row
            while ultima_fila > 1 and ws.cell(row=ultima_fila, column=1).value is None:
                ultima_fila -= 1
            borde = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin")
                )
            for row in ws.iter_rows(min_row=1, max_row=ultima_fila):
                for cell in row:
                    cell.border = borde
        return self
    
    def aplicar_color_filas(self, hojas_excluir, color_diccionario):
        """
        Colorea filas según diccionario {nombre_fila: color_hex}.
        Busca el valor en columna A y colorea toda la fila.
        hojas_excluir: lista de hojas donde NO aplicar
        """
        for sheet_name in self.wb.sheetnames:
            if sheet_name in hojas_excluir:
                continue
            ws = self.wb[sheet_name]
            for nombre_fila, color_hex in color_diccionario.items():
                fill = PatternFill(start_color=color_hex,
                                   end_color=color_hex,
                                   fill_type="solid")
                for row in ws.iter_rows(min_col=1, max_col=1,
                                        min_row=1, max_row=ws.max_row):
                    for cell in row:
                        if cell.value == nombre_fila:
                            for c in ws[cell.row]:
                                c.fill = fill
                                c.font = Font(bold=True)
        return self
    
    def aplicar_sangria(self, hojas_excluir, lista_sangria, switch=1):
        """
        Aplica sangría a filas indicadas.
        switch=1: solo aplica a columna A
        switch=0: aplica a toda la fila
        """
        for sheet_name in self.wb.sheetnames:
            if sheet_name in hojas_excluir:
                continue
            ws = self.wb[sheet_name]
            for nombre_fila in lista_sangria:
                pos_fila = None
                for row in ws.iter_rows(min_row=1, max_row=ws.max_row,
                                        min_col=1, max_col=1):
                    for cell in row:
                        if cell.value == nombre_fila:
                            pos_fila = cell.row
                            break
                    if pos_fila is not None:
                        break
                if pos_fila is not None:
                    if switch == 1:
                        cell = ws.cell(row=pos_fila, column=1)
                        cell.alignment = Alignment(
                            horizontal=None,
                            indent=(cell.alignment.indent or 0) + 2
                            )
                    else:
                        for cell in ws[pos_fila]:
                            cell.alignment = Alignment(
                                horizontal=None,
                                indent=(cell.alignment.indent or 0) + 2
                                )
        return self
    
    def aplicar_negrita(self, hojas_excluir, lista_negrita, switch=1):
        """
        Aplica negrita a filas indicadas.
        switch=1: solo aplica a columna A
        switch=0: aplica a toda la fila
        """
        for sheet_name in self.wb.sheetnames:
            if sheet_name in hojas_excluir:
                continue
            ws = self.wb[sheet_name]
            for nombre_fila in lista_negrita:
                pos_fila = None
                for row in ws.iter_rows(min_row=1, max_row=ws.max_row,
                                       min_col=1, max_col=1):
                    for cell in row:
                        if cell.value == nombre_fila:
                            pos_fila = cell.row
                            break
                    if pos_fila is not None:
                        break
                if pos_fila is not None:
                    if switch == 1:
                        cell = ws.cell(row=pos_fila, column=1)
                        cell.font = Font(bold=True)
                    else:
                        for cell in ws[pos_fila]:
                            cell.font = Font(bold=True)
        return self
    
    def insertar_filas(self, hojas_excluir, lista_insertar, insertar, max_filas_vacias):
        """
        Inserta filas después de valores indicados en columna A.
        hojas_excluir: hojas donde NO aplicar
        lista_insertar: valores en col A donde insertar filas después
        insertar: cantidad de filas a insertar
        max_filas_vacias: límite de filas vacías para detener búsqueda
        """
        for sheet_name in self.wb.sheetnames:
            if sheet_name in hojas_excluir:
                continue
            ws = self.wb[sheet_name]
            filas_vacias = 0
            ultima_fila = ws.max_row

            for row_idx in range(1, ultima_fila + 1):
                celda = ws.cell(row=row_idx, column=1)
                if celda.value in lista_insertar:
                    ws.insert_rows(row_idx + 1, amount=insertar)
                    filas_vacias = 0
                elif celda.value is None:
                    filas_vacias += 1
                    if filas_vacias >= max_filas_vacias:
                        break
                else:
                    filas_vacias = 0
        return self

    def guardar(self):
        """Guarda el workbook en la misma ruta."""
        self.wb.save(self.ruta)
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        return self
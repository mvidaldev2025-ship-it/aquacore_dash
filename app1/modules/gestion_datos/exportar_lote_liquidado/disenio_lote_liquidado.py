# modules/gestion_datos/exportar_lote_liquidado/disenio_lote_liquidado.py
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Border, Side


class DisenioLoteLiquidado:

    def __init__(self, ruta):
        self.ruta = ruta
        self.wb = None

    def cargar(self):
        self.wb = load_workbook(self.ruta)
        return self

    def ocultar_cuadricula(self):
        for sheet_name in self.wb.sheetnames:
            self.wb[sheet_name].sheet_view.showGridLines = False
        return self

    def colorear_encabezado(self, color_hex="1a1a2e", color_texto="FFFFFF"):
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            fill = PatternFill(start_color=color_hex,
                               end_color=color_hex,
                               fill_type="solid")
            font = Font(bold=True, color=color_texto)
            for cell in ws[1]:
                cell.fill = fill
                cell.font = font
        return self

    def bordes_encabezado(self):
        for sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
            borde = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="medium")
            )
            for cell in ws[1]:
                cell.border = borde
        return self

    def ajustar_ancho_columnas(self, extra=2, maximo=50):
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
                ws.column_dimensions[col_letter].width = min(max_length + extra, maximo)
        return self

    def guardar(self):
        self.wb.save(self.ruta)
        return self
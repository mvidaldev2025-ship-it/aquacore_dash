# modules/compras_k/componentes/dashboard_reporte/boton_exportar_reporte/exportador_reporte_k.py
import io
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

MODO_SERVIDOR = False
RUTA_SALIDA = r"C:\exportaciones_galveilla\kardex"

RELLENO_POR_TIPO = {
    "header_grupo": PatternFill("solid", fgColor="F1EFE8"),
    "total_grupo":  PatternFill("solid", fgColor="F1EFE8"),
    "calculada":    PatternFill("solid", fgColor="E6F1FB"),
}
NEGRITA_TIPOS = {"header_grupo", "total_grupo", "calculada"}


def _string_a_numero(valor):
    if valor is None or valor == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    try:
        limpio = str(valor).strip().replace(".", "").replace(",", ".")
        return float(limpio)
    except (TypeError, ValueError):
        return None


class ExportadorReporteK:
    
    def armar_workbook(self, filas, periodos, empresas, sectores, fecha_desde, fecha_hasta) -> Workbook:
        wb = Workbook()
        ws = wb.active
        ws.title = "Reporte"

        nombre_empresas = ", ".join(empresas) if empresas else "GENERAL"
        ws.cell(row=2, column=1,
                value=f"Reporte de Compras y Ventas — {nombre_empresas}").font = Font(bold=True, size=13)

        nombre_sectores = ", ".join(sectores) if sectores else "TODOS"
        ws.cell(row=4, column=1, value=f"Sectores: {nombre_sectores}")
        
        fd = datetime.fromisoformat(fecha_desde).strftime("%d/%m/%Y") if fecha_desde else ""
        fh = datetime.fromisoformat(fecha_hasta).strftime("%d/%m/%Y") if fecha_hasta else ""
        ws.cell(row=6, column=1, value=f"Desde: {fd}   Hasta: {fh}")

        columnas = ["Categoria", *periodos, "Total anual", "Promedio mensual"]
        for j, titulo in enumerate(columnas, start=1):
            ws.cell(row=8, column=j, value=titulo).font = Font(bold=True)

        for i, f in enumerate(filas, start=9):
            tipo = f.get("tipo_fila", "")
            valores = [
                f.get("categoria"),
                *[_string_a_numero(f.get(p)) for p in periodos],
                _string_a_numero(f.get("total_anual")),
                _string_a_numero(f.get("promedio_mensual")),
            ]
            for j, valor in enumerate(valores, start=1):
                c = ws.cell(row=i, column=j, value=valor)
                if tipo in NEGRITA_TIPOS:
                    c.font = Font(bold=True)
                if tipo in RELLENO_POR_TIPO:
                    c.fill = RELLENO_POR_TIPO[tipo]
                if j > 1 and isinstance(valor, float):
                    c.number_format = "#,##0.00"

        ws.column_dimensions["A"].width = 42
        for j in range(2, len(columnas) + 1):
            ws.column_dimensions[get_column_letter(j)].width = 16

        return wb

    def exportar(self, filas, periodos, empresas, sectores, fecha_desde, fecha_hasta) -> str:
        import tempfile
        nombre_empresas = ", ".join(empresas) if empresas else "GENERAL"
        fecha_archivo = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = f"Reporte_Kardex_{nombre_empresas.replace(', ', '_')}_{fecha_archivo}.xlsx"
        wb = self.armar_workbook(filas, periodos, empresas, sectores, fecha_desde, fecha_hasta)  # ← sectores
        if MODO_SERVIDOR:
            ruta = os.path.join(tempfile.gettempdir(), nombre)
        else:
            os.makedirs(RUTA_SALIDA, exist_ok=True)
            ruta = os.path.join(RUTA_SALIDA, nombre)
        wb.save(ruta)
        return ruta
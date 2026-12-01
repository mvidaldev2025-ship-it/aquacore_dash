# modules/compras_k/componentes/dashboard_reporte/boton_exportar_reporte/disenio_reporte_k.py
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side


class DisenioReporteK:

    def __init__(self, ruta: str):
        self.ruta = ruta
        self.wb = None
        self.ws = None
        self.fila_encabezado = None
        self.col_inicio = None
        self.col_fin = None

    def cargar(self, nombre_hoja: str = "Reporte") -> "DisenioReporteK":
        self.wb = load_workbook(self.ruta)
        self.ws = self.wb[nombre_hoja]
        return self

    def ocultar_cuadricula(self) -> "DisenioReporteK":
        self.ws.sheet_view.showGridLines = False
        return self
    
    def detectar_rango(self, col_busqueda: int = 1,
                       texto_encabezado: str = "Categoria") -> int:
        for fila in self.ws.iter_rows():
            for celda in fila:
                if celda.column == col_busqueda and celda.value == texto_encabezado:
                    self.fila_encabezado = celda.row
                    self.col_inicio = col_busqueda
                    col = col_busqueda
                    while self.ws.cell(row=self.fila_encabezado, column=col).value is not None:
                        col += 1
                    self.col_fin = col - 1
                    return self.col_fin
        raise ValueError(f"No se encontró '{texto_encabezado}' en la columna {col_busqueda}")
    
    def colorear_fondo(self, lista_valores: list[str],
                       color_fondo: str,
                       col_desde: int = None,
                       col_hasta: int = None,
                       col_busqueda: int = 1,
                       max_filas_vacias: int = 4) -> "DisenioReporteK":
        fill = PatternFill("solid", fgColor=color_fondo)
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0
            if valor not in lista_valores:
                continue
            for col in range(c_desde, c_hasta + 1):
                self.ws.cell(row=row_idx, column=col).fill = fill
        return self
    
    def colorear_letra(self, lista_valores: list[str],
                       color_letra: str,
                       col_desde: int = None,
                       col_hasta: int = None,
                       col_busqueda: int = 1,
                       max_filas_vacias: int = 4) -> "DisenioReporteK":
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0
            if valor not in lista_valores:
                continue
            for col in range(c_desde, c_hasta + 1):
                celda = self.ws.cell(row=row_idx, column=col)
                bold_actual = celda.font.bold if celda.font else False
                celda.font = Font(color=color_letra, bold=bold_actual)
        return self
    
    def aplicar_negrita(self, lista_valores: list[str],
                        col_desde: int = None,
                        col_hasta: int = None,
                        col_busqueda: int = 1,
                        max_filas_vacias: int = 3) -> "DisenioReporteK":
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0
            if valor not in lista_valores:
                continue
            for col in range(c_desde, c_hasta + 1):
                celda = self.ws.cell(row=row_idx, column=col)
                color_actual = celda.font.color.rgb if celda.font and celda.font.color and celda.font.color.type == "rgb" else "000000"
                celda.font = Font(bold=True, color=color_actual)
        return self
    
    
    def aplicar_sangria(self, lista_valores: list[str],
                        modo: str = "incluir",
                        col_aplicar: int = 1,
                        col_busqueda: int = 1,
                        nivel: int = 2,
                        max_filas_vacias: int = 3) -> "DisenioReporteK":
        """
        modo='incluir' : aplica sangria a las filas que ESTAN en lista_valores
        modo='excluir' : aplica sangria a las filas que NO ESTAN en lista_valores
        col_aplicar    : columna donde se pone la sangria
        col_busqueda   : columna donde busca el valor
        nivel          : nivel de sangria
        """
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0

            if modo == "incluir" and valor not in lista_valores:
                continue
            if modo == "excluir" and valor in lista_valores:
                continue

            celda = self.ws.cell(row=row_idx, column=col_aplicar)
            celda.alignment = Alignment(
                indent=(celda.alignment.indent or 0) + nivel
            )
        return self
    
    def aplicar_borde(self, lista_valores: list[str],
                      modo: str = "top",
                      col_desde: int = None,
                      col_hasta: int = None,
                      col_busqueda: int = 1,
                      max_filas_vacias: int = 3) -> "DisenioReporteK":
        """
        modo         : 'top', 'bottom', 'left', 'right'
        col_desde    : columna inicio del borde, None = self.col_inicio
        col_hasta    : columna fin del borde, None = self.col_fin
        col_busqueda : columna donde busca el valor
        """
        linea = Side(style="thin")
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0
            if valor not in lista_valores:
                continue
            for col in range(c_desde, c_hasta + 1):
                celda = self.ws.cell(row=row_idx, column=col)
                b = celda.border
                if modo == "top":
                    celda.border = Border(top=linea, bottom=b.bottom, left=b.left, right=b.right)
                elif modo == "bottom":
                    celda.border = Border(top=b.top, bottom=linea, left=b.left, right=b.right)
                elif modo == "left":
                    celda.border = Border(top=b.top, bottom=b.bottom, left=linea, right=b.right)
                elif modo == "right":
                    celda.border = Border(top=b.top, bottom=b.bottom, left=b.left, right=linea)
        return self
    
    def suma_vertical(self, nombre_inicio: str,
                      nombre_fin: str,
                      nombre_resultado: str,
                      col_desde: int = None,
                      col_hasta: int = None,
                      col_busqueda: int = 1,
                      max_filas_vacias: int = 3) -> "DisenioReporteK":
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        fila_inicio = None
        fila_fin = None
        fila_resultado = None
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0
            if valor == nombre_inicio:
                fila_inicio = row_idx
            if valor == nombre_fin:
                fila_fin = row_idx
            if valor == nombre_resultado:
                fila_resultado = row_idx

        if fila_inicio is None or fila_fin is None:
            return self

        if fila_resultado is None:
            self.ws.insert_rows(fila_fin + 1)
            fila_resultado = fila_fin + 1
            self.ws.cell(row=fila_resultado, column=col_busqueda).value = nombre_resultado

        for col in range(c_desde, c_hasta + 1):
            col_letra = self.ws.cell(row=fila_inicio, column=col).column_letter
            celda = self.ws.cell(row=fila_resultado, column=col)
            celda.value = f"=SUM({col_letra}{fila_inicio + 1}:{col_letra}{fila_fin - 1})"
            celda.number_format = "#,##0.00"

        return self
    
    def suma_horizontal(self, lista_valores: list[str],
                        modo: str = "incluir",
                        col_desde: int = None,
                        col_hasta: int = None,
                        col_resultado: int = None,
                        col_busqueda: int = 1,
                        max_filas_vacias: int = 3) -> "DisenioReporteK":
        """
        modo='incluir' : suma las filas que ESTAN en lista_valores
        modo='excluir' : suma las filas que NO ESTAN en lista_valores
        col_desde      : columna inicio de la suma
        col_hasta      : columna fin de la suma
        col_resultado  : columna donde pone el resultado
        col_busqueda   : columna donde busca el valor
        """
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        c_resultado = col_resultado if col_resultado is not None else self.col_fin
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0

            if modo == "incluir" and valor not in lista_valores:
                continue
            if modo == "excluir" and valor in lista_valores:
                continue

            col_desde_letra = self.ws.cell(row=row_idx, column=c_desde).column_letter
            col_hasta_letra = self.ws.cell(row=row_idx, column=c_hasta).column_letter
            celda_resultado = self.ws.cell(row=row_idx, column=c_resultado)
            celda_resultado.value = f"=SUM({col_desde_letra}{row_idx}:{col_hasta_letra}{row_idx})"
            celda_resultado.number_format = "#,##0.00"
        return self
    
    def promedio_horizontal(self, lista_valores: list[str],
                            modo: str = "incluir",
                            col_desde: int = None,
                            col_hasta: int = None,
                            col_resultado: int = None,
                            col_busqueda: int = 1,
                            max_filas_vacias: int = 3) -> "DisenioReporteK":
        c_desde = col_desde if col_desde is not None else self.col_inicio
        c_hasta = col_hasta if col_hasta is not None else self.col_fin
        c_resultado = col_resultado if col_resultado is not None else self.col_fin
        filas_vacias = 0

        for row_idx in range(self.fila_encabezado, self.ws.max_row + 1):
            valor = self.ws.cell(row=row_idx, column=col_busqueda).value
            if valor is None:
                filas_vacias += 1
                if filas_vacias >= max_filas_vacias:
                    break
                continue
            filas_vacias = 0

            if modo == "incluir" and valor not in lista_valores:
                continue
            if modo == "excluir" and valor in lista_valores:
                continue

            col_desde_letra = self.ws.cell(row=row_idx, column=c_desde).column_letter
            col_hasta_letra = self.ws.cell(row=row_idx, column=c_hasta).column_letter
            celda_resultado = self.ws.cell(row=row_idx, column=c_resultado)
            celda_resultado.value = f"=AVERAGE({col_desde_letra}{row_idx}:{col_hasta_letra}{row_idx})"
            celda_resultado.number_format = "#,##0.00"
        return self
    
    
    
    def formula_calculada(self, nombre_fila: str, nombres_sumandos: list[str],
                      col_desde: int, col_hasta: int,
                      col_busqueda: int = 1, max_filas_vacias: int = 4) -> "DisenioReporteK":
        """
        Inserta fórmulas Excel en la fila cuyo col_busqueda == nombre_fila.
        La fórmula es la suma algebraica de las filas cuyos nombres están en nombres_sumandos.
        Cada sumando es un nombre de fila ya existente en la hoja.
        """
        # Localizar fila destino
        fila_destino = None
        for fila in self.ws.iter_rows():
            for celda in fila:
                if celda.column == col_busqueda and celda.value == nombre_fila:
                    fila_destino = celda.row
                    break
            if fila_destino:
                break
        if not fila_destino:
            return self

        # Localizar filas de cada sumando
        filas_sumandos = {}
        for fila in self.ws.iter_rows():
            for celda in fila:
                if celda.column == col_busqueda and celda.value in nombres_sumandos:
                    filas_sumandos[celda.value] = celda.row
            if len(filas_sumandos) == len(nombres_sumandos):
                break

    # Insertar fórmula en cada columna del rango
        for col in range(col_desde, col_hasta + 1):
            partes = []
            for nombre in nombres_sumandos:
                if nombre in filas_sumandos:
                    from openpyxl.utils import get_column_letter
                    letra = get_column_letter(col)
                    partes.append(f"{letra}{filas_sumandos[nombre]}")
            if partes:
                formula = "=" + "+".join(partes)
                self.ws.cell(row=fila_destino, column=col, value=formula)

        return self
    
    
    def guardar(self) -> "DisenioReporteK":
        self.wb.save(self.ruta)
        return self
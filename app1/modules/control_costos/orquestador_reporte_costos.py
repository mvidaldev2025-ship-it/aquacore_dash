# modules/control_costos/orquestador_reporte_costos.py
from modules.control_costos.procesador_reporte_costos import ProcesadorReporteCostos
from modules.control_costos.diccionarios_costos import (
    color_diccionario, color_diccionario2, color_diccionario3,
    Lista_sangria, lista_negrita
)


class OrquestadorReporteCostos:

    def obtener_empresas(self):
        procesador = ProcesadorReporteCostos()
        procesador.procesar()
        return [{"label": e, "value": e} for e in procesador.empresas]

    def obtener_sectores(self, empresa):
        procesador = ProcesadorReporteCostos(empresa=empresa)
        procesador.procesar()
        return [{"label": s, "value": s} for s in procesador.sectores]

    def obtener_fechas_corte(self, empresa, sector):
        procesador = ProcesadorReporteCostos(empresa=empresa, sector=sector)
        procesador.procesar()
        return [{"label": f, "value": f} for f in procesador.fechas_corte]

    def consultar(self, empresa, sector, fecha_corte):
        procesador = ProcesadorReporteCostos(
            empresa=empresa,
            sector=sector,
            fecha_corte=fecha_corte
        )
        procesador.procesar()
        return procesador.diccionario_corridas

    def construir_tabla(self, df):
        import dash_ag_grid as dag

        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('0').lstrip('#')
            if len(hex_color) == 6:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                return f"rgb({r},{g},{b})"
            return "white"

        todos_colores = {}
        todos_colores.update(color_diccionario)
        todos_colores.update(color_diccionario2)
        todos_colores.update(color_diccionario3)

        records = df.to_dict("records")
        
        for record in records:
            item = str(record.get("ITEM", ""))
            bg = "white"
            for nombre, color in todos_colores.items():
                if nombre == item:
                    bg = hex_to_rgb(color)
                    break
            record["_bg"] = bg
            record["_bold"] = "700" if (item in lista_negrita or item in todos_colores) else "400"
            record["_indent"] = "24px" if item in Lista_sangria else "12px"
        records_grid = [r for r in records if r.get("ITEM") != "MORTALIDAD DIARIA"] 
        col_defs = []
        for i, col in enumerate(df.columns):
            if i == 0:
                col_def = {
                    "field": col,
                    "headerName": col,
                    "pinned": "left",
                    "minWidth": 220,
                }
            else:
                col_def = {
                    "field": col,
                    "headerName": col,
                    "minWidth": 130,
                }
            col_defs.append(col_def)

        return dag.AgGrid(
            rowData=records_grid,
            columnDefs=col_defs,
            defaultColDef={
                "resizable": True,
                "sortable": False,
                "filter": False,
                "cellStyle": {
                    "function": """
                        params.colDef.pinned === 'left'
                        ? {
                            'textAlign': 'left',
                            'fontSize': '12px',
                            'paddingLeft': params.data._indent,
                            'backgroundColor': params.data._bg,
                            'fontWeight': params.data._bold
                          }
                        : {
                            'textAlign': 'right',
                            'fontSize': '12px',
                            'backgroundColor': params.data._bg,
                            'fontWeight': params.data._bold
                          }
                    """
                }
            },
            getRowStyle={
                "function": "{'backgroundColor': params.data._bg, 'fontWeight': params.data._bold}"
            },
            style={"height": "600px", "width": "100%"},
            className="ag-theme-alpine",
            dashGridOptions={
                "suppressMovableColumns": True,
                "headerHeight": 40,
                "suppressHorizontalScroll": False,
            }
        )
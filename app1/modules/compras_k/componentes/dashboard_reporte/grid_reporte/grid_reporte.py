# modules/compras_k/componentes/dashboard_reporte/grid_reporte/grid_reporte.py
from dash import html, dcc, Input, Output
import dash_ag_grid as dag

COLOR_POR_TIPO = {
    "separador":        {"bg": "transparent", "bold": "400"},
    "separador_titulo": {"bg": "#FDE9D9",     "bold": "700"},
    "header_grupo":     {"bg": "#FDE9D9",     "bold": "700"},
    "detalle":          {"bg": "transparent", "bold": "400"},
    "total_grupo":      {"bg": "#FDE9D9",     "bold": "700"},
    "calculada":        {"bg": "#FDE9D9",     "bold": "700"},
    "grupo_cantidad":   {"bg": "#FDE9D9",     "bold": "700"},
}


def _formatear_numero(valor):
    if valor is None:
        return ""
    try:
        return f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return ""


def grid_reporte_layout(prefijo=""):
    return html.Div([
        dcc.Loading(
            type="default",
            children=dag.AgGrid(
                id=f"{prefijo}gr-grid",
                rowData=[],
                columnDefs=[],
                defaultColDef={
                    "resizable": True,
                    "sortable": False,
                    "filter": False,
                    "editable": False,
                    "cellStyle": {
                        "function": """
                            params.colDef.pinned === 'left'
                            ? {'textAlign': 'left', 'fontSize': '12px',
                               'fontWeight': params.data ? params.data._bold : '400',
                               'backgroundColor': params.data ? params.data._bg : 'transparent',
                               'paddingLeft': params.data && params.data.tipo_fila === 'detalle' ? '30px' : '10px',
                               'borderTop': params.data && params.data.tipo_fila === 'total_grupo' ? '1px solid #000000' : 'none',
                               'borderBottom': params.data && params.data.tipo_fila === 'header_grupo' ? '1px solid #000000' : 'none'}
                            : {'textAlign': 'right', 'fontSize': '12px',
                               'fontWeight': params.data ? params.data._bold : '400',
                               'backgroundColor': params.data ? params.data._bg : 'transparent',
                               'borderTop': params.data && params.data.tipo_fila === 'total_grupo' ? '1px solid #000000' : 'none',
                               'borderBottom': params.data && params.data.tipo_fila === 'header_grupo' ? '1px solid #000000' : 'none'}
                        """
                    },
                },
                getRowStyle={"function": "params.data ? {'backgroundColor': params.data._bg} : {}"},
                dashGridOptions={
                    "animateRows": True,
                    "headerHeight": 40,
                    "suppressMovableColumns": True,
                },
                style={"height": "600px", "width": "100%"},
                className="ag-theme-alpine",
            )
        )
    ], style={"width": "100%"})


def grid_reporte_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}gr-grid", "rowData"),
        Output(f"{prefijo}gr-grid", "columnDefs"),
        Input(f"{prefijo}bc-store-resultado", "data"),
        prevent_initial_call=True
    )
    def actualizar_grid(resultado):
        if not resultado:
            return [], []

        filas = resultado.get("filas", [])
        periodos = resultado.get("periodos", [])

        for f in filas:
            estilo = COLOR_POR_TIPO.get(f.get("tipo_fila"), {"bg": "transparent", "bold": "400"})
            f["_bg"] = estilo["bg"]
            f["_bold"] = estilo["bold"]
            for p in periodos:
                f[p] = _formatear_numero(f.get(p))
            f["total_anual"] = _formatear_numero(f.get("total_anual"))
            f["promedio_mensual"] = _formatear_numero(f.get("promedio_mensual"))

        col_defs = [
            {"field": "categoria", "headerName": "Categoria", "pinned": "left", "minWidth": 260},
            *[{"field": p, "headerName": p, "minWidth": 120} for p in periodos],
            {"field": "total_anual", "headerName": "Total anual", "minWidth": 140},
            {"field": "promedio_mensual", "headerName": "Promedio mensual", "minWidth": 150},
        ]
        return filas, col_defs
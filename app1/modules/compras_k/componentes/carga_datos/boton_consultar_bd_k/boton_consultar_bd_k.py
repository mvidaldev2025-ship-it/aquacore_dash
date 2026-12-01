# modules/compras_k/componentes/carga_datos/boton_consultar_bd_k/boton_consultar_bd_k.py
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
import dash


def boton_consultar_bd_k_layout(prefijo=""):
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-database me-2"),
            "Consultar BD"
        ], id=f"{prefijo}btn-consultar-bd-k", color="secondary", n_clicks=0),
        dcc.Loading(
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-consultar-bd-k-output")
        ),
        dcc.Store(id=f"{prefijo}store-consultar-bd-k"),
    ], style={"display": "inline-block"})


def boton_consultar_bd_k_callbacks(app, prefijo="", orquestador=None):
    @app.callback(
        Output(f"{prefijo}grid-k", "rowData", allow_duplicate=True),
        Output(f"{prefijo}grid-k", "columnDefs", allow_duplicate=True),
        Output(f"{prefijo}loading-consultar-bd-k-output", "children"),
        Output(f"{prefijo}store-completo-k", "data", allow_duplicate=True),
        Input(f"{prefijo}btn-consultar-bd-k", "n_clicks"),
        prevent_initial_call=True
    )
    def consultar(n):
        if not n:
            raise dash.exceptions.PreventUpdate
        try:
            records = orquestador.ejecutar()
            if not records:
                return [], [], "Sin datos", []
            selector_col = {
                "headerName": "",
                "field": "__select__",
                "checkboxSelection": True,
                "headerCheckboxSelection": True,
                "width": 45,
                "pinned": "left",
                "sortable": False,
                "filter": False,
                "resizable": False,
                "editable": False,
                "lockPinned": True,
            }
            keys = [k for k in records[0].keys() if k != "__row_id"]
            columnas = [{"headerName": str(col), "field": str(col), "editable": True} for col in keys]
            return records, [selector_col] + columnas, "Completado", records
        except Exception as e:
            return dash.no_update, dash.no_update, f"Error: {str(e)}", dash.no_update
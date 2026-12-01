# modules/compras_k/componentes/dashboard_reporte/boton_consultar/boton_consultar.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc


def boton_consultar_layout(prefijo=""):
    return html.Div([
        html.Label("\u00a0", style={"fontSize": "11px", "marginBottom": "4px"}),
        dbc.Button([
            html.I(className="fas fa-search me-2"), "Consultar"
        ], id=f"{prefijo}bc-btn-consultar", color="primary", n_clicks=0),

        dcc.Loading(
            id=f"{prefijo}bc-loading",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}bc-loading-output")
        ),

        dcc.Store(id=f"{prefijo}bc-store-resultado"),

    ], style={"display": "flex", "flexDirection": "column"})


def boton_consultar_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}bc-store-resultado", "data"),
        Output(f"{prefijo}bc-loading-output", "children"),
        Input(f"{prefijo}bc-btn-consultar", "n_clicks"),
        State(f"{prefijo}ff-store-fechas", "data"),
        State(f"{prefijo}fe-store-empresas", "data"),
        State(f"{prefijo}fs-store-sectores", "data"),
        prevent_initial_call=True
    )
    def consultar(n_clicks, fechas, empresas, sectores):
        if not n_clicks or orquestador is None:
            return None, ""
        resultado = orquestador.ejecutar(
            fecha_desde=(fechas or {}).get("fecha_desde"),
            fecha_hasta=(fechas or {}).get("fecha_hasta"),
            empresas=(empresas or {}).get("empresas") or None,
            sectores=(sectores or {}).get("sectores") or None,
        )
        return resultado, ""
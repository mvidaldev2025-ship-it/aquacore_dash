# components/parametros_proyeccion/pp_filtros.py
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc


def pp_filtros_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Label("Empresa", style={"fontSize": "12px",
                                         "color": "var(--color-text-secondary)",
                                         "marginBottom": "4px"}),
            dcc.Dropdown(id=f"{prefijo}pp-empresa",
                         options=[], value=None,
                         placeholder="Selecciona empresa...",
                         style={"minWidth": "220px"})
        ], style={"display": "flex", "flexDirection": "column"}),

        html.Div([
            html.Label("Sector", style={"fontSize": "12px",
                                        "color": "var(--color-text-secondary)",
                                        "marginBottom": "4px"}),
            dcc.Dropdown(id=f"{prefijo}pp-sector",
                         options=[], value=None,
                         placeholder="Selecciona sector...",
                         style={"minWidth": "140px"})
        ], style={"display": "flex", "flexDirection": "column"}),

    ], style={"display": "flex", "gap": "12px",
              "flexWrap": "wrap", "alignItems": "flex-end"})


def pp_filtros_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}pp-empresa", "options"),
        Input(f"{prefijo}pp-empresa", "id"),
        prevent_initial_call=False
    )
    def cargar_empresas(_):
        return orquestador.obtener_empresas() if orquestador else []

    @app.callback(
        Output(f"{prefijo}pp-sector", "options"),
        Output(f"{prefijo}pp-sector", "value"),
        Input(f"{prefijo}pp-empresa", "value"),
        prevent_initial_call=True
    )
    def cargar_sectores(empresa):
        if not empresa:
            return [], None
        return orquestador.obtener_sectores(empresa) if orquestador else [], None
# modules/control_costos/planificador/componentes/panel_resultados/panel_resultados.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc

from .kpis_resultados.kpis_resultados import kpis_resultados_layout
from .resumen_financiero.resumen_financiero import resumen_financiero_layout
from .tabla_eventos.tabla_eventos import tabla_eventos_layout


def panel_resultados_layout(prefijo=""):
    return html.Div(id=f"{prefijo}contenedor-resultados")


def panel_resultados_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}contenedor-resultados", "children"),
        Input(f"{prefijo}store-datos-cosecha", "data"),
        prevent_initial_call=True
    )
    def mostrar_resultados(data):
        if not data:
            return None

        return html.Div([
            html.Hr(),
            html.Div("Resultados del escenario",
                     style={"fontSize": "15px", "fontWeight": "500", "marginBottom": "12px"}),
            kpis_resultados_layout(data),
            dbc.Row([
                dbc.Col(resumen_financiero_layout(data), width=6),
                dbc.Col(tabla_eventos_layout(data), width=6),
            ])
        ])
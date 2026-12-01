# modules/compras_k/componentes/dashboard_reporte/filtro_fechas/filtro_fechas.py
from datetime import date
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc


def filtro_fechas_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Label("Desde", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)", "marginBottom": "4px"}),
            dbc.Input(id=f"{prefijo}ff-fecha-desde", type="date",
                      value=date.today().replace(month=1, day=1).isoformat())
        ], style={"display": "flex", "flexDirection": "column"}),

        html.Div([
            html.Label("Hasta", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)", "marginBottom": "4px"}),
            dbc.Input(id=f"{prefijo}ff-fecha-hasta", type="date",
                      value=date.today().isoformat())
        ], style={"display": "flex", "flexDirection": "column"}),

        dcc.Store(id=f"{prefijo}ff-store-fechas"),
    ], style={"display": "flex", "gap": "12px"})


def filtro_fechas_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}ff-store-fechas", "data"),
        Input(f"{prefijo}ff-fecha-desde", "value"),
        Input(f"{prefijo}ff-fecha-hasta", "value"),
        prevent_initial_call=False
    )
    def actualizar_store(fecha_desde, fecha_hasta):
        return {"fecha_desde": fecha_desde, "fecha_hasta": fecha_hasta}
# modules/compras_k/componentes/dashboard_reporte/label_sectores_seleccionados/label_sectores_seleccionados.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc


def label_sectores_seleccionados_layout(prefijo=""):
    return html.Div([
        html.Span("Sectores seleccionados: ", style={"fontSize": "12px",
                  "color": "var(--color-text-secondary)"}),
        html.Div(id=f"{prefijo}lss-chips",
                 style={"display": "inline-flex", "gap": "6px", "flexWrap": "wrap"}),
    ])


def label_sectores_seleccionados_callbacks(app, prefijo="", store_id=""):

    @app.callback(
        Output(f"{prefijo}lss-chips", "children"),
        Input(store_id, "data"),
        prevent_initial_call=False
    )
    def pintar_chips(data):
        sectores = (data or {}).get("sectores", [])
        if not sectores:
            return html.Span("Todos", style={"fontSize": "12px",
                              "color": "var(--color-text-secondary)"})
        return [dbc.Badge(s, color="warning", pill=True, className="me-1")
                for s in sectores]
# modules/compras_k/componentes/dashboard_reporte/label_empresas_seleccionadas/label_empresas_seleccionadas.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc


def label_empresas_seleccionadas_layout(prefijo=""):
    return html.Div([
        html.Span("Empresas seleccionadas: ", style={"fontSize": "12px",
                  "color": "var(--color-text-secondary)"}),
        html.Div(id=f"{prefijo}les-chips",
                 style={"display": "inline-flex", "gap": "6px", "flexWrap": "wrap"}),
    ])


def label_empresas_seleccionadas_callbacks(app, prefijo="", store_id=""):

    @app.callback(
        Output(f"{prefijo}les-chips", "children"),
        Input(store_id, "data"),
        prevent_initial_call=False
    )
    def pintar_chips(data):
        empresas = (data or {}).get("empresas", [])
        if not empresas:
            return html.Span("Todas", style={"fontSize": "12px",
                              "color": "var(--color-text-secondary)"})
        return [dbc.Badge(e, color="primary", pill=True, className="me-1") for e in empresas]
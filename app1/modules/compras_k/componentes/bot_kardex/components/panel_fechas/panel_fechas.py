# modules/compras_k/componentes/bot_kardex/components/panel_fechas/panel_fechas.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc


def panel_fechas_layout():
    return html.Div([

        html.Div(
            html.Span("Rango de fechas",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
            style={"marginBottom": "12px"}
        ),

        dbc.Row([
            dbc.Col([
                html.Label("Desde", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)"}),
                dbc.Input(id="bk-fecha-desde", type="date", size="sm")
            ], width=6),
            dbc.Col([
                html.Label("Hasta", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)"}),
                dbc.Input(id="bk-fecha-hasta", type="date", size="sm")
            ], width=6),
        ]),

        html.Div(id="bk-fechas-feedback",
                 style={"fontSize": "11px",
                        "color": "var(--color-danger)",
                        "marginTop": "6px"})

    ], style={"background": "var(--color-background-primary)",
              "border": "1px solid #dee2e6",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px",
              "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
              "height": "100%" })


def panel_fechas_callbacks(app):

    @app.callback(
        Output("bk-fechas-feedback", "children"),
        Input("bk-fecha-desde", "value"),
        Input("bk-fecha-hasta", "value"),
        prevent_initial_call=True
    )
    def validar_fechas(desde, hasta):
        if desde and hasta and hasta < desde:
            return "La fecha hasta no puede ser menor que la fecha desde."
        return ""
# modules/compras_k/componentes/bot_kardex/components/panel_empresas/panel_empresas.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc
from dash import dcc


def panel_empresas_layout():
    return html.Div([

        html.Div(
            html.Span("Empresas",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
            style={"marginBottom": "12px"}
        ),

        html.Label("Selecciona una o más empresas",
                   style={"fontSize": "11px",
                          "color": "var(--color-text-secondary)",
                          "marginBottom": "4px"}),

        dcc.Dropdown(id="bk-dd-empresas",
                     options=[],
                     value=None,
                     multi=True,
                     placeholder="Selecciona empresas...",
                     style={"fontSize": "12px"}),

    ], style={"background": "var(--color-background-primary)",
              "border": "1px solid #dee2e6",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px",
              "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
              "height": "100%" })


def panel_empresas_callbacks(app, orquestador=None):

    @app.callback(
        Output("bk-dd-empresas", "options"),
        Input("bk-dd-empresas", "id"),
        prevent_initial_call=False
    )
    def cargar_empresas(_):
        if orquestador is None:
            return []
        nombres = orquestador.obtener_lista_nombres()
        return [{"label": n, "value": n} for n in nombres]
# modules/compras_k/componentes/bot_kardex/components/switch_modo_completo/switch_modo_completo.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc


def switch_modo_completo_layout():
    return html.Div([

        html.Div(
            html.Span("Modo completo",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
            style={"marginBottom": "12px"}
        ),

        dbc.Switch(id="bk-switch-modo-completo",
                   label="Descarga + procesa + carga al grid",
                   value=False,
                   style={"fontSize": "12px", "marginBottom": "8px"}),

        html.Div(id="bk-div-banner-completo",
                 style={"display": "none"},
                 children=[
                     dbc.Alert([
                         html.I(className="fas fa-bolt me-2"),
                         "Después de descargar, los archivos se procesarán y cargarán automáticamente al grid."
                     ],
                     color="info",
                     style={"fontSize": "11px", "padding": "8px 12px"})
                 ]),

    ], style={"background": "var(--color-background-primary)",
              "border": "1px solid #dee2e6",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px",
              "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
              "height": "100%" })


def switch_modo_completo_callbacks(app):

    @app.callback(
        Output("bk-div-banner-completo", "style"),
        Input("bk-switch-modo-completo", "value"),
        prevent_initial_call=False
    )
    def toggle_banner(modo_completo):
        if modo_completo:
            return {"display": "block"}
        return {"display": "none"}
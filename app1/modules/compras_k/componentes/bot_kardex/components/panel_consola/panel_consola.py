# modules/compras_k/componentes/bot_kardex/components/panel_consola/panel_consola.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc

def panel_consola_layout():
    return html.Div([
        html.Div([
            html.Span("Consola",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
            dbc.Badge("Sin ejecutar", id="bk-badge-consola",
                      color="secondary",
                      style={"fontSize": "10px"})
        ], style={"display": "flex", "justifyContent": "space-between",
                  "alignItems": "center", "marginBottom": "12px"}),

        html.Div(id="bk-log",
                 style={"background": "#f8f9fa",
                        "borderRadius": "6px",
                        "padding": "10px",
                        "fontFamily": "monospace",
                        "fontSize": "11px",
                        "height": "150px",
                        "overflowY": "auto",
                        "color": "#555"},
                 children="Esperando inicio..."),

        dbc.Progress(id="bk-progress",
                     value=0,
                     style={"height": "4px", "marginTop": "8px"}),

    ], style={
        "background": "#ffffff",
        "border": "1px solid #dee2e6",
        "borderRadius": "8px",
        "padding": "12px 14px",
        "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
        "height": "100%" 
    })

def panel_consola_callbacks(app):
   pass
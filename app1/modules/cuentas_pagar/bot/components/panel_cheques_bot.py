# components/finanzas/cuentas_pagar/bot/panel_cheques_bot.py
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc


def panel_cheques_bot_layout():
    return html.Div([
        html.Div([
            html.Span("Cheques",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #1D9E75",
                             "paddingLeft": "8px"}),
            dbc.Badge("En espera", id="bot-badge-che",
                      color="secondary",
                      style={"fontSize": "10px"})
        ], style={"display": "flex", "justifyContent": "space-between",
                  "alignItems": "center", "marginBottom": "12px"}),

        html.Label("Empresas", style={"fontSize": "11px",
                   "color": "var(--color-text-secondary)",
                   "marginBottom": "4px"}),
        dcc.Dropdown(id="bot-dd-empresas-che",
                     options=[],
                     value=None,
                     multi=True,
                     placeholder="Selecciona empresas...",
                     style={"fontSize": "12px", "marginBottom": "10px"}),

        dbc.Row([
            dbc.Col([
                html.Label("Desde", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)"}),
                dbc.Input(id="bot-fecha-desde-che", type="date", size="sm")
            ], width=6),
            dbc.Col([
                html.Label("Hasta", style={"fontSize": "11px",
                           "color": "var(--color-text-secondary)"}),
                dbc.Input(id="bot-fecha-hasta-che", type="date", size="sm")
            ], width=6),
        ], className="mb-3"),

        html.Div(id="bot-log-che",
                 style={"background": "var(--color-background-secondary)",
                        "borderRadius": "var(--border-radius-md)",
                        "padding": "10px",
                        "fontFamily": "monospace",
                        "fontSize": "11px",
                        "height": "120px",
                        "overflowY": "auto",
                        "color": "var(--color-text-secondary)"},
                 children="Esperando inicio...")

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def panel_cheques_bot_callbacks(app, orquestador=None):

    @app.callback(
        Output("bot-dd-empresas-che", "options"),
        Input("bot-dd-empresas-che", "id"),
        prevent_initial_call=False
    )
    def cargar_empresas_che(_):
        if orquestador is None:
            return []
        nombres = orquestador.obtener_lista_nombres()
        return [{"label": n, "value": n} for n in nombres]
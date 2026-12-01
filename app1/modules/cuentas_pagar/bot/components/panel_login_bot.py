# components/finanzas/cuentas_pagar/bot/panel_login_bot.py
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc


def panel_login_bot_layout():
    return html.Div([
        html.Div([
            html.Span("Acceso al sistema",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
        ], style={"marginBottom": "12px"}),

        dbc.Switch(id="bot-switch-auto",
                   label="Login automático",
                   value=True,
                   style={"fontSize": "12px", "marginBottom": "8px"}),

        # Credenciales — solo en modo auto
        html.Div(id="bot-div-credenciales", children=[
            dbc.Row([
                dbc.Col([
                    html.Label("Usuario", style={"fontSize": "11px",
                               "color": "var(--color-text-secondary)"}),
                    dbc.Input(id="bot-input-usuario", type="text",
                              placeholder="usuario@empresa.com", size="sm")
                ], width=6),
                dbc.Col([
                    html.Label("Contraseña", style={"fontSize": "11px",
                               "color": "var(--color-text-secondary)"}),
                    dbc.Input(id="bot-input-password", type="password",
                              placeholder="••••••••", size="sm")
                ], width=6),
            ])
        ]),

        # Botón abrir navegador — solo en modo manual
        html.Div(id="bot-div-manual", children=[
            dbc.Button([html.I(className="fas fa-globe me-2"),
                        "Abrir navegador"],
                       id="bot-btn-abrir-nav",
                       color="outline-primary", size="sm",
                       style={"width": "100%"})
        ], style={"display": "none"}),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def panel_login_bot_callbacks(app):

    @app.callback(
        Output("bot-div-credenciales", "style"),
        Output("bot-div-manual", "style"),
        Input("bot-switch-auto", "value"),
        prevent_initial_call=False
    )
    def toggle_login(auto):
        if auto:
            return {"display": "block"}, {"display": "none"}
        return {"display": "none"}, {"display": "block"}
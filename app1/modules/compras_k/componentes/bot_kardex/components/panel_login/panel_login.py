# modules/compras_k/componentes/bot_kardex/components/panel_login/panel_login.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc


def panel_login_layout():
    return html.Div([

        html.Div(
            html.Span("Acceso al sistema",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
            style={"marginBottom": "12px"}
        ),

        dbc.Switch(id="bk-switch-auto",
                   label="Login automático",
                   value=True,
                   style={"fontSize": "12px", "marginBottom": "8px"}),

        html.Div(id="bk-div-credenciales", children=[
            dbc.Row([
                dbc.Col([
                    html.Label("Usuario", style={"fontSize": "11px",
                               "color": "var(--color-text-secondary)"}),
                    dbc.Input(id="bk-input-usuario", type="text",
                              placeholder="usuario@empresa.com", size="sm")
                ], width=6),
                dbc.Col([
                    html.Label("Contraseña", style={"fontSize": "11px",
                               "color": "var(--color-text-secondary)"}),
                    dbc.Input(id="bk-input-password", type="password",
                              placeholder="••••••••", size="sm")
                ], width=6),
            ])
        ]),

        html.Div(id="bk-div-manual", children=[
            dbc.Button([
                html.I(className="fas fa-globe me-2"),
                "Abrir navegador"
            ],
            id="bk-btn-abrir-nav",
            color="outline-primary", size="sm",
            style={"width": "100%"})
        ], style={"display": "none"}),

    ], style={"background": "var(--color-background-primary)",
              "border": "1px solid #dee2e6",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px",
              "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
              "height": "100%" })


def panel_login_callbacks(app):

    @app.callback(
        Output("bk-div-credenciales", "style"),
        Output("bk-div-manual", "style"),
        Input("bk-switch-auto", "value"),
        prevent_initial_call=False
    )
    def toggle_login(auto):
        if auto:
            return {"display": "block"}, {"display": "none"}
        return {"display": "none"}, {"display": "block"}
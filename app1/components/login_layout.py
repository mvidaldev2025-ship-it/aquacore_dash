# C:\Aquacore_Dash\app1\components\login_layout.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def login_layout():
    return html.Div([

        html.Div([

            # Logo
            html.Div([
                html.I(className="fas fa-water",
                       style={"fontSize": "36px", "color": "#2196f3",
                              "marginBottom": "8px", "display": "block"}),
                html.Div([
                    html.Span("Aqua", style={"color": "#e8edf2", "fontWeight": "700"}),
                    html.Span("Core", style={"color": "#2196f3", "fontWeight": "700"}),
                ], style={"fontSize": "24px", "lineHeight": "1"}),
                html.P("",
                       style={"fontSize": "11.5px",
                              "color": "var(--color-text-tertiary)",
                              "margin": "4px 0 0"}),
            ], style={"textAlign": "center", "marginBottom": "24px"}),

            html.Div("Usuario",
                     style={"fontSize": "11.5px",
                            "color": "var(--color-text-secondary)",
                            "marginBottom": "4px"}),
            dbc.Input(
                id="login-username",
                type="text",
                placeholder="",
                debounce=False,
                n_submit=0,
                style={"marginBottom": "14px",
                       "background": "var(--color-background-secondary)",
                       "border": "1px solid var(--color-border-primary)",
                       "color": "var(--color-text-primary)",
                       "fontSize": "13px"}
            ),

            html.Div("Contraseña",
                     style={"fontSize": "11.5px",
                            "color": "var(--color-text-secondary)",
                            "marginBottom": "4px"}),
            dbc.Input(
                id="login-password",
                type="password",
                placeholder="",
                debounce=False,
                n_submit=0,
                style={"marginBottom": "18px",
                       "background": "var(--color-background-secondary)",
                       "border": "1px solid var(--color-border-primary)",
                       "color": "var(--color-text-primary)",
                       "fontSize": "13px"}
            ),

            html.Div(id="login-feedback",
                     style={"minHeight": "24px", "marginBottom": "8px"}),

            html.Button(
                "Iniciar sesión",
                id="login-btn",
                n_clicks=0,
                className="btn-aqua-login"
            ),

        ], className="aqua-login-card"),

        html.Div("Gentech © 2025-2026", className="aqua-login-footer"),

    ], className="aqua-login-page")


def login_callbacks(app):
    from database.auth import validar_login

    @app.callback(
        Output("session-store", "data"),
        Output("login-feedback", "children"),
        Input("login-btn", "n_clicks"),
        Input("login-username", "n_submit"),
        Input("login-password", "n_submit"),
        State("login-username", "value"),
        State("login-password", "value"),
        prevent_initial_call=True
    )
    def intentar_login(n_btn, n_usr, n_pwd, username, password):
        if not (n_btn or n_usr or n_pwd):
            return dash.no_update, dash.no_update
        usuario = validar_login(username or "", password or "")
        if usuario:
            return usuario, ""
        return dash.no_update, html.Div([
            html.I(className="fas fa-exclamation-circle me-1"),
            "Usuario o contraseña incorrectos."
        ], className="aqua-alert aqua-alert-error")
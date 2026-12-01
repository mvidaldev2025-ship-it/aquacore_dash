# components/navbar.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def navbar_layout():
    return html.Div([

        html.Div([

            # Hamburguesa
            html.Button(
                html.I(className="fas fa-bars",
                       style={"fontSize": "15px",
                              "color": "var(--color-text-secondary)"}),
                id="btn-hamburguesa",
                n_clicks=0,
                style={"background": "none", "border": "none",
                       "cursor": "pointer", "padding": "4px 8px",
                       "borderRadius": "4px"}
            ),

            # Logo
            html.A([
                html.I(className="fas fa-water",
                       style={"fontSize": "18px", "color": "#2196f3",
                              "marginRight": "8px"}),
                html.Span([
                    html.Span("Aqua", style={"color": "#e8edf2", "fontWeight": "700"}),
                    html.Span("Core", style={"color": "#2196f3", "fontWeight": "700"}),
                ], style={"fontSize": "16px"}),
            ], href="/", style={"textDecoration": "none",
                                "display": "flex", "alignItems": "center"}),

            # Espacio
            html.Div(style={"flex": "1"}),

            # Badge usuario
            html.Div(id="navbar-user-badge"),

            # Botón cerrar sesión
            dbc.Button(
                html.I(className="fas fa-power-off"),
                id="btn-cerrar-sesion",
                color="link",
                size="sm",
                title="Cerrar sesión",
                style={"color": "var(--color-text-tertiary)",
                       "fontSize": "15px", "padding": "4px 8px"}
            ),

        ], className="aqua-navbar"),

        # Modal confirmación logout
        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle("Cerrar sesión")),
            dbc.ModalBody(
                html.Div([
                    html.I(className="fas fa-sign-out-alt",
                           style={"fontSize": "32px",
                                  "color": "var(--color-accent-light)",
                                  "marginBottom": "12px"}),
                    html.P("¿Deseas cerrar la sesión actual?",
                           className="fw-bold mb-1"),
                    html.P("Serás redirigido al login.",
                           style={"fontSize": "12px",
                                  "color": "var(--color-text-secondary)"}),
                ], style={"textAlign": "center", "padding": "8px"})
            ),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id="btn-cancelar-logout",
                           color="secondary", size="sm", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-sign-out-alt me-2"),
                    "Cerrar sesión"
                ], id="btn-confirmar-logout", color="danger", size="sm"),
            ], style={"justifyContent": "center"}),
        ], id="modal-logout", centered=True, size="sm"),

    ])


def navbar_callbacks(app):

    # Badge con nombre del usuario
    @app.callback(
        Output("navbar-user-badge", "children"),
        Input("session-store", "data"),
    )
    def actualizar_badge(session):
        if not session:
            return ""
        nombre   = session.get("nombre", session.get("username", "?"))
        username = session.get("username", "?")
        iniciales = "".join(p[0].upper() for p in nombre.split()[:2]) or "U"
        return html.Div([
            html.Span("Usuario",
                      style={"fontSize": "10px",
                             "color": "var(--color-text-tertiary)",
                             "marginRight": "4px"}),
            html.Span(username,
                      style={"fontSize": "12px",
                             "color": "var(--color-text-secondary)",
                             "marginRight": "6px"}),
            html.Div(iniciales, style={
                "width": "26px", "height": "26px",
                "borderRadius": "50%",
                "background": "var(--color-accent-primary)",
                "display": "flex", "alignItems": "center",
                "justifyContent": "center",
                "fontSize": "11px", "fontWeight": "700", "color": "#fff"
            }),
        ], style={"display": "flex", "alignItems": "center"})

    # Abrir/cerrar modal
    @app.callback(
        Output("modal-logout", "is_open"),
        Input("btn-cerrar-sesion", "n_clicks"),
        Input("btn-cancelar-logout", "n_clicks"),
        Input("btn-confirmar-logout", "n_clicks"),
        prevent_initial_call=True
    )
    def toggle_modal(n_abrir, n_cancelar, n_confirmar):
        tid = callback_context.triggered_id
        if tid == "btn-cerrar-sesion":
            return True
        return False

    # Logout — limpiar session
    @app.callback(
        Output("session-store", "data", allow_duplicate=True),
        Input("btn-confirmar-logout", "n_clicks"),
        prevent_initial_call=True
    )
    def logout(n):
        if n:
            return None
        return dash.no_update
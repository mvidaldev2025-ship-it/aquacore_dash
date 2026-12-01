# components/proyecciones/panel_bio_proy.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def panel_bio_proy_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Parámetros biológicos",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #BA7517",
                             "paddingLeft": "8px"}),
        ], style={"marginBottom": "10px"}),

        # Gr/día
        html.Div([
            html.Div([
                html.Span("Gr / día", style={"fontSize": "11px",
                          "color": "var(--color-text-secondary)"}),
                html.Span(id=f"{prefijo}proy-bio-gr-val",
                          style={"fontSize": "11px", "fontWeight": "500",
                                 "color": "#185FA5"})
            ], style={"display": "flex", "justifyContent": "space-between",
                      "marginBottom": "2px"}),
            dcc.Slider(id=f"{prefijo}proy-bio-gr",
                       min=0.05, max=0.60, step=0.01, value=0.29,
                       marks=None, tooltip={"always_visible": False})
        ], style={"marginBottom": "10px"}),

        # Mortalidad
        html.Div([
            html.Div([
                html.Span("Mortalidad % / día", style={"fontSize": "11px",
                          "color": "var(--color-text-secondary)"}),
                html.Span(id=f"{prefijo}proy-bio-mort-val",
                          style={"fontSize": "11px", "fontWeight": "500",
                                 "color": "#185FA5"})
            ], style={"display": "flex", "justifyContent": "space-between",
                      "marginBottom": "2px"}),
            dcc.Slider(id=f"{prefijo}proy-bio-mort",
                       min=0.01, max=5.0, step=0.01, value=0.32,
                       marks=None, tooltip={"always_visible": False})
        ], style={"marginBottom": "10px"}),

        # Botón restaurar
        dbc.Button([
            html.I(className="fas fa-undo me-2"),
            "Restaurar estimados"
        ], id=f"{prefijo}proy-bio-btn-restaurar",
           color="outline-secondary", size="sm",
           style={"width": "100%", "fontSize": "11px"}),

        dcc.Store(id=f"{prefijo}proy-bio-store-estimados"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def panel_bio_proy_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}proy-bio-gr-val", "children"),
        Input(f"{prefijo}proy-bio-gr", "value"),
        prevent_initial_call=False
    )
    def mostrar_gr(val):
        return f"{val:.2f}" if val else "—"

    @app.callback(
        Output(f"{prefijo}proy-bio-mort-val", "children"),
        Input(f"{prefijo}proy-bio-mort", "value"),
        prevent_initial_call=False
    )
    def mostrar_mort(val):
        return f"{val:.2f}%" if val else "—"

    @app.callback(
        Output(f"{prefijo}proy-bio-gr", "value"),
        Output(f"{prefijo}proy-bio-mort", "value"),
        Input(f"{prefijo}proy-bio-store-estimados", "data"),
        prevent_initial_call=True
    )
    def cargar_sliders(estimados):
        if not estimados:
            return dash.no_update, dash.no_update
        return estimados.get("gr_dia", 0.29), estimados.get("mortalidad", 0.32)

    @app.callback(
        Output(f"{prefijo}proy-bio-gr", "value", allow_duplicate=True),
        Output(f"{prefijo}proy-bio-mort", "value", allow_duplicate=True),
        Input(f"{prefijo}proy-bio-btn-restaurar", "n_clicks"),
        State(f"{prefijo}proy-bio-store-estimados", "data"),
        prevent_initial_call=True
    )
    def restaurar(n, estimados):
        if not n or not estimados:
            return dash.no_update, dash.no_update
        return (
            estimados.get("gr_dia", 0.29),
            estimados.get("mortalidad", 0.32)
        )
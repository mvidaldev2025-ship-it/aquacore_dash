# components/proyecciones/panel_dias_proy.py
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
import dash


def panel_dias_proy_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Días a proyectar",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #185FA5",
                             "paddingLeft": "8px"}),
        ], style={"marginBottom": "10px"}),

        html.Div([
            dbc.Input(id=f"{prefijo}proy-dia-1",
                      type="number", value=7,
                      min=1, max=200, step=1, size="sm",
                      placeholder="+días"),
            dbc.Input(id=f"{prefijo}proy-dia-2",
                      type="number", value=14,
                      min=1, max=200, step=1, size="sm",
                      placeholder="+días"),
            dbc.Input(id=f"{prefijo}proy-dia-3",
                      type="number", value=21,
                      min=1, max=200, step=1, size="sm",
                      placeholder="+días"),
        ], style={"display": "flex", "gap": "6px", "marginBottom": "10px"}),

        dbc.Button([
            html.I(className="fas fa-chart-line me-2"),
            "Proyectar"
        ], id=f"{prefijo}proy-btn-proyectar",
           color="primary", size="sm",
           style={"width": "100%", "fontSize": "11px"}),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def panel_dias_proy_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}proy-dia-1", "value"),
        Output(f"{prefijo}proy-dia-2", "value"),
        Output(f"{prefijo}proy-dia-3", "value"),
        Input(f"{prefijo}proy-store-reales", "data"),
        prevent_initial_call=True
    )
    def set_dias_default(reales):
        if not reales:
            return dash.no_update, dash.no_update, dash.no_update
        return 7, 14, 21
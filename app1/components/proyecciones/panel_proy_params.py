# components/proyecciones/panel_proy_params.py
from dash import html, dcc
import dash_bootstrap_components as dbc


def panel_proy_params_layout(prefijo=""):
    return html.Div([
        html.Div([
            html.Span("Sensibilidad",
                      style={"fontSize": "12px", "fontWeight": "500",
                             "borderLeft": "3px solid #7F77DD",
                             "paddingLeft": "8px"})
        ], style={"marginBottom": "10px"}),

        # Tipo venta
        html.Div([
            html.Label("Tipo venta", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "2px"}),
            dcc.Dropdown(id=f"{prefijo}proy-pp-tipo",
                         options=[
                             {"label": "Entero", "value": "entero"},
                             {"label": "Cola",   "value": "cola"}
                         ],
                         value="entero",
                         clearable=False,
                         style={"fontSize": "12px"})
        ], style={"marginBottom": "8px"}),

        # Gr / día
        html.Div([
            html.Label("Gr / día", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "2px"}),
            dbc.Input(id=f"{prefijo}proy-pp-gr",
                      type="number", value=0.29, step=0.001,
                      style={"fontSize": "12px", "height": "32px"})
        ], style={"marginBottom": "8px"}),

        # Mortalidad
        html.Div([
            html.Label("Mortalidad % / día", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "2px"}),
            dbc.Input(id=f"{prefijo}proy-pp-mort",
                      type="number", value=0.32, step=0.001,
                      style={"fontSize": "12px", "height": "32px"})
        ], style={"marginBottom": "8px"}),

        # FCA
        html.Div([
            html.Label("FCA", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "2px"}),
            dbc.Input(id=f"{prefijo}proy-pp-fca",
                      type="number", value=1.5, step=0.01,
                      style={"fontSize": "12px", "height": "32px"})
        ], style={"marginBottom": "8px"}),

        # Precio balanceado
        html.Div([
            html.Label("Precio bal. ($/lb)", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "2px"}),
            dbc.Input(id=f"{prefijo}proy-pp-pbal",
                      type="number", value=0.45, step=0.01,
                      style={"fontSize": "12px", "height": "32px"})
        ], style={"marginBottom": "8px"}),

        # CAP
        html.Div([
            html.Label("CAP ($/ha/día)", style={"fontSize": "11px",
                       "color": "var(--color-text-secondary)",
                       "marginBottom": "2px"}),
            dbc.Input(id=f"{prefijo}proy-pp-cap",
                      type="number", value=2.30, step=0.01,
                      style={"fontSize": "12px", "height": "32px"})
        ], style={"marginBottom": "12px"}),

        # Botón
        dbc.Button([
            html.I(className="fas fa-calculator me-2"),
            "Recalcular sensibilidad"
        ], id=f"{prefijo}proy-pp-btn-recalcular",
           color="primary", size="sm",
           style={"width": "100%", "fontSize": "11px"}),

        dcc.Store(id=f"{prefijo}proy-pp-store"),

    ], style={"background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})
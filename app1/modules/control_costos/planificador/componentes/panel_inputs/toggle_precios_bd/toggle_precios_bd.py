# modules/control_costos/planificador/componentes/panel_inputs/toggle_precios_bd/toggle_precios_bd.py
from dash import html
import dash_bootstrap_components as dbc


def toggle_precios_bd_layout(prefijo=""):
    return html.Div([
        dbc.Switch(
            id=f"{prefijo}toggle-precios-bd",
            label="Precios desde base de datos",
            value=True,
            style={"fontSize": "13px"}
        )
    ], style={"marginBottom": "10px"})




































# modules/control_costos/planificador/componentes/panel_inputs/boton_calcular/boton_calcular.py
from dash import html
import dash_bootstrap_components as dbc


def boton_calcular_layout(prefijo=""):
    return dbc.Button(
        [html.I(className="fas fa-calculator me-2"), "Calcular escenario"],
        id=f"{prefijo}btn-calcular",
        color="primary",
        n_clicks=0
    )
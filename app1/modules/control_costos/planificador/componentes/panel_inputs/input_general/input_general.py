# modules/control_costos/planificador/componentes/panel_inputs/input_general/input_general.py
from dash import html
import dash_bootstrap_components as dbc


def input_general_layout(prefijo, input_id, label, valor_default, step=0.01, tipo="number"):
    return html.Div([
        html.Span(label, style={"fontSize": "12px", "color": "var(--color-text-secondary)"}),
        dbc.Input(
            id=f"{prefijo}input-{input_id}",
            type=tipo,
            value=valor_default,
            step=step,
            style={"fontSize": "12px", "width": "80px", "textAlign": "right"}
        )
    ], style={
        "display": "flex",
        "justifyContent": "space-between",
        "alignItems": "center",
        "marginBottom": "6px"
    })














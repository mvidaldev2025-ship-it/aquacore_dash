# modules/control_costos/planificador/componentes/modal_cosecha/boton_reset/boton_reset.py
from dash import html, Input, Output
import dash_bootstrap_components as dbc

MAX_RALEOS = 5


def boton_reset_layout(prefijo=""):
    return dbc.Button(
        [html.I(className="fas fa-undo me-2"), "Reset"],
        id=f"{prefijo}btn-reset",
        color="warning",
        outline=True,
        n_clicks=0
    )


def boton_reset_callbacks(app, prefijo=""):

    outputs = (
        [Output(f"{prefijo}btn-generar", "n_clicks")] +
        [Output(f"{prefijo}cam-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}gr-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}precio-raleo-{i}", "value") for i in range(1, MAX_RALEOS + 1)] +
        [Output(f"{prefijo}cam-pesca", "value")] +
        [Output(f"{prefijo}gr-pesca", "value")] +
        [Output(f"{prefijo}precio-pesca", "value")] +
        [Output(f"{prefijo}num-raleos", "value")] +
        [Output(f"{prefijo}toggle-precios-bd", "value")]
    )

    @app.callback(
        outputs,
        Input(f"{prefijo}btn-reset", "n_clicks"),
        prevent_initial_call=True
    )
    def reset_modal(n):
        return [0] + [None] * (MAX_RALEOS * 3) + [None, None, None, 1, [True]]
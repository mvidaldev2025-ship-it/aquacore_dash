from dash import Input, Output
import dash_bootstrap_components as dbc

MAX_RALEOS = 5


def boton_cancelar_layout(prefijo=""):
    return dbc.Button(
        "Cancelar",
        id=f"{prefijo}btn-cancelar",
        color="secondary",
        n_clicks=0
    )


def boton_cancelar_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}modal-cosecha", "is_open", allow_duplicate=True),
        Input(f"{prefijo}btn-cancelar", "n_clicks"),
        prevent_initial_call=True
    )
    def cerrar_modal(n):
        return False
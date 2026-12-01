# modules/compras_k/componentes/boton_exportar_plantilla_k/boton_exportar_plantilla_k.py
import os
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
import dash

RUTA_PLANTILLA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "..", "..","..",
    "assets", "plantillas", "plantilla_proveedores.xlsx"
)

def boton_exportar_plantilla_k_layout(prefijo=""):
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-download me-2"), "Plantilla"
        ], id=f"{prefijo}btn-plantilla-k", color="secondary", size="sm", n_clicks=0),
        dcc.Download(id=f"{prefijo}download-plantilla-k")
    ], style={"display": "inline-block"})


def boton_exportar_plantilla_k_callbacks(app, prefijo=""):

    @app.callback(
        Output(f"{prefijo}download-plantilla-k", "data"),
        Input(f"{prefijo}btn-plantilla-k", "n_clicks"),
        prevent_initial_call=True
    )
    def descargar(n):
        if not n:
            return dash.no_update
        return dcc.send_file(RUTA_PLANTILLA, "plantilla_proveedores.xlsx")
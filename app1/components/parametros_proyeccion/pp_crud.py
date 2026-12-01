# components/parametros_proyeccion/pp_crud.py
from dash import html, dcc
import dash_bootstrap_components as dbc

from components.parametros_proyeccion.pp_filtros import pp_filtros_layout
from components.parametros_proyeccion.pp_tabla import pp_tabla_layout
from components.parametros_proyeccion.pp_modal import pp_modal_layout

from components.parametros_proyeccion.pp_filtros import pp_filtros_callbacks
from components.parametros_proyeccion.pp_tabla import pp_tabla_callbacks
from components.parametros_proyeccion.pp_modal import pp_modal_callbacks


def pp_crud_layout(prefijo=""):
    return html.Div([

        # Header
        html.Div([
            html.P(
                "El registro más reciente por empresa / sector / parámetro "
                "es el vigente para los cálculos de proyección.",
                style={"fontSize": "11px",
                       "color": "var(--color-text-tertiary)", "margin": "0"}
            ),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                       id=f"{prefijo}pp-btn-nuevo",
                       color="success", n_clicks=0)
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between", "marginBottom": "1rem"}),

        # Tabla
        pp_tabla_layout(prefijo=prefijo),

        # Modal
        pp_modal_layout(prefijo=prefijo),

        # Feedback
        dbc.Alert(id=f"{prefijo}pp-feedback",
                  is_open=False, duration=4000,
                  style={"marginTop": "8px", "fontSize": "13px"}),

        # Stores
        dcc.Store(id=f"{prefijo}pp-store-data"),
        dcc.Store(id=f"{prefijo}pp-store-id-seleccionado"),
        dcc.Store(id=f"{prefijo}pp-store-modo"),
    ])


def pp_crud_callbacks(app, prefijo="", orquestador=None):
    pp_filtros_callbacks(app, prefijo=prefijo, orquestador=orquestador)
    pp_tabla_callbacks(app,  prefijo=prefijo, orquestador=orquestador)
    pp_modal_callbacks(app,  prefijo=prefijo, orquestador=orquestador)
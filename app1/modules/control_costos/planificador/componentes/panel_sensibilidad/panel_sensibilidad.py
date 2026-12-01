# modules/control_costos/planificador/componentes/panel_sensibilidad/panel_sensibilidad.py
from dash import html, Input, Output, State,dcc
import dash_bootstrap_components as dbc

from .tabla_sensibilidad.tabla_sensibilidad import tabla_sensibilidad_layout
#from .grafica_tornado.grafica_tornado import grafica_tornado_layout


def panel_sensibilidad_layout(prefijo=""):
    return html.Div([
        #dcc.Store(id=f"{prefijo}store-datos-sensibilidad"),
        html.Div(id=f"{prefijo}contenedor-sensibilidad")
        ])


def panel_sensibilidad_callbacks(app, prefijo="", orquestador_sensibilidad=None):

    @app.callback(
        Output(f"{prefijo}contenedor-sensibilidad", "children"),
        Output(f"{prefijo}store-datos-sensibilidad", "data"),
        Input(f"{prefijo}store-datos-cosecha", "data"),
        State(f"{prefijo}input-cap-dia", "value"),
        State(f"{prefijo}input-fca", "value"),
        State(f"{prefijo}input-precio-bal", "value"),
        State(f"{prefijo}input-cam-pre", "value"),
        State(f"{prefijo}input-cam-eng", "value"),
        State(f"{prefijo}input-precio-larva", "value"),
        State(f"{prefijo}input-dias", "value"),
        State(f"{prefijo}input-hectareas", "value"),
        prevent_initial_call=True
    )
    def mostrar_sensibilidad(data, cap_dia, fca, precio_bal,
                             cam_pre, cam_eng, precio_larva, dias, hectareas):
        if not data:
            return None

        inputs = {
            "cap_dia":            cap_dia,
            "fca":                fca,
            "precio_bal":         precio_bal,
            "cam_m2_pre":         cam_pre,
            "cam_m2_eng":         cam_eng,
            "precio_larva_millar": precio_larva,
            "dias":               dias,
            "hectareas":          hectareas
        }

        sensibilidad = orquestador_sensibilidad.calcular(data, inputs)

        return html.Div([
            html.Hr(),
            html.Div("Análisis de sensibilidad",
                     style={"fontSize": "15px", "fontWeight": "500", "marginBottom": "12px"}),
            dbc.Row([
                dbc.Col(tabla_sensibilidad_layout(sensibilidad), width=6),
                #dbc.Col(grafica_tornado_layout(sensibilidad), width=6),
            ])
        ]),sensibilidad
# modules/control_costos/planificador/componentes/panel_inputs/panel_inputs.py
from dash import html
import dash_bootstrap_components as dbc
from .input_general.input_general import input_general_layout
from .toggle_precios_bd.toggle_precios_bd import toggle_precios_bd_layout
from .boton_calcular.boton_calcular import boton_calcular_layout
from .boton_exportar_pdf.boton_exportar_pdf import boton_exportar_pdf_layout


def panel_inputs_layout(prefijo=""):
    return dbc.Card([
        dbc.CardBody([
            html.H6("Parámetros de entrada", className="mb-3",
                    style={"fontSize": "13px", "fontWeight": "500"}),
            dbc.Row([
                dbc.Col([
                    input_general_layout(prefijo, "cap-dia", "CAP Día", 45.0),
                    input_general_layout(prefijo, "fca", "FCA", 1.30),
                    input_general_layout(prefijo, "dias", "Días", 70, step=1),
                ], width=4),
                dbc.Col([
                    input_general_layout(prefijo, "precio-bal", "Precio Lb Balanceado", 0.50),
                    input_general_layout(prefijo, "cam-pre", "Cam m² (Pre)", 25, step=0.01),
                    input_general_layout(prefijo, "hectareas", "Hectáreas", 1.0),
                ], width=4),
                dbc.Col([
                    input_general_layout(prefijo, "cam-eng", "Cam m² (Eng)", 18, step=0.01),
                    input_general_layout(prefijo, "precio-larva", "Precio Millar Larva", 2.30),
                ], width=4),
            ]),
            html.Hr(),
            html.Div([
                html.Div([
                    boton_calcular_layout(prefijo),
                    boton_exportar_pdf_layout(prefijo),
                ], style={"display": "flex", "gap": "8px"})
            ], style={"display": "flex", "justifyContent": "flex-end", "alignItems": "center"})
        ])
    ], style={"marginBottom": "16px"})
from .componentes.panel_inputs.panel_inputs import panel_inputs_layout
from .componentes.panel_precria.panel_precria import panel_precria_layout, panel_precria_callbacks
from .componentes.modal_cosecha.modal_cosecha import modal_cosecha_layout, modal_cosecha_callbacks
from .componentes.panel_resultados.panel_resultados import panel_resultados_layout, panel_resultados_callbacks
from .componentes.panel_sensibilidad.panel_sensibilidad import panel_sensibilidad_layout, panel_sensibilidad_callbacks
from .logica.orquestador_simulador import OrquestadorSimulador
from .logica.orquestador_sensibilidad import OrquestadorSensibilidad
from .componentes.panel_inputs.boton_exportar_pdf.boton_exportar_pdf import boton_exportar_pdf_callbacks
from dash import html, dcc

def planificador_layout(prefijo=""):
    return html.Div([
        dcc.Store(id=f"{prefijo}store-datos-precria"),
        dcc.Store(id=f"{prefijo}store-datos-sensibilidad"),
        panel_precria_layout(prefijo),
        panel_inputs_layout(prefijo),
        modal_cosecha_layout(prefijo),
        panel_resultados_layout(prefijo),
        panel_sensibilidad_layout(prefijo),
    ], id="contenedor-planificador")


def planificador_callbacks(app, prefijo=""):
    orquestador            = OrquestadorSimulador()
    orquestador_sens       = OrquestadorSensibilidad()
    modal_cosecha_callbacks(app, prefijo, orquestador=orquestador)
    panel_precria_callbacks(app, prefijo)
    panel_resultados_callbacks(app, prefijo)
    panel_sensibilidad_callbacks(app, prefijo, orquestador_sensibilidad=orquestador_sens)
    boton_exportar_pdf_callbacks(app, prefijo)
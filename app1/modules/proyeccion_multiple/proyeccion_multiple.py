# modules/proyeccion_multiple/proyeccion_multiple.py
from dash import html
from modules.proyeccion_multiple.componentes.filtros_pm.filtros_pm import (
    filtros_pm_layout,
    filtros_pm_callbacks
)
from modules.proyeccion_multiple.componentes.tabla_pm.tabla_pm import (
    tabla_pm_layout,
    tabla_pm_callbacks
)


def proyeccion_multiple_layout(prefijo=""):
    return html.Div([
        filtros_pm_layout(prefijo=prefijo),
        tabla_pm_layout(prefijo=prefijo),
    ])


def proyeccion_multiple_callbacks(app, prefijo="", orquestador=None):
    filtros_pm_callbacks(app, prefijo=prefijo, orquestador=orquestador)
    tabla_pm_callbacks(app, prefijo=prefijo, orquestador=orquestador)
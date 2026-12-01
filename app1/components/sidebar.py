# components/sidebar.py
from dash import html, Input, Output, dcc
import dash_bootstrap_components as dbc


MENU_SECTIONS = [
    {
        "label": None,
        "items": [
            {"nombre": "Inicio", "ruta": "/", "icono": "fas fa-home", "activo": True},
        ]
    },
    {
        "label": "CORRIDAS",
        "items": [
            {"nombre": "Carga de corridas",    "ruta": "/corridas",  "icono": "fas fa-upload",   "activo": True},
            {"nombre": "Llenado de plantilla", "ruta": "/corridas",  "icono": "fas fa-file-alt", "activo": True},
        ]
    },
    {
        "label": "CONTROL DE COSTOS",
        "items": [
            {"nombre": "Vista tabular",    "ruta": "/control-costos", "icono": "fas fa-table",        "activo": True},
            {"nombre": "Vista reporte",    "ruta": "/control-costos", "icono": "fas fa-file-invoice",  "activo": True},
            {"nombre": "Análisis",         "ruta": "/control-costos", "icono": "fas fa-chart-bar",     "activo": True},
            {"nombre": "Seguimiento",      "ruta": "/control-costos", "icono": "fas fa-binoculars",    "activo": True},
            {"nombre": "Simulador",        "ruta": "/control-costos", "icono": "fas fa-sliders-h",     "activo": True},
            {"nombre": "Proyecciones",     "ruta": "/control-costos", "icono": "fas fa-chart-line",    "activo": True},
            {"nombre": "Proy. múltiple",   "ruta": "/control-costos", "icono": "fas fa-layer-group",   "activo": True},
            {"nombre": "Lotes liquidados", "ruta": "/control-costos", "icono": "fas fa-check-double",  "activo": False},
        ]
    },
    {
        "label": "GESTIÓN DE DATOS",
        "items": [
            {"nombre": "Carga semanal",     "ruta": "/gestion-datos", "icono": "fas fa-calendar-week",  "activo": True},
            {"nombre": "Precio balanceado", "ruta": "/gestion-datos", "icono": "fas fa-fish",            "activo": True},
            {"nombre": "Precio camarón",    "ruta": "/gestion-datos", "icono": "fas fa-tag",             "activo": True},
            {"nombre": "Estándares",        "ruta": "/gestion-datos", "icono": "fas fa-ruler-combined",  "activo": True},
            {"nombre": "Estándares curva",  "ruta": "/gestion-datos", "icono": "fas fa-wave-square",     "activo": True},
            {"nombre": "Costos AP",         "ruta": "/gestion-datos", "icono": "fas fa-coins",           "activo": True},
        ]
    },
    {
        "label": "ADMINISTRACIÓN",
        "items": [
            {"nombre": "Usuarios y roles", "ruta": "/admin/usuarios", "icono": "fas fa-users-cog", "activo": False},
        ]
    },
]


def sidebar_layout():
    items = []
    for sec in MENU_SECTIONS:
        if sec["label"]:
            items.append(
                html.Div(sec["label"], className="sidebar-section-label")
            )
        for item in sec["items"]:
            if item["activo"]:
                items.append(
                    dcc.Link([
                        html.I(className=item["icono"]),
                        html.Span(item["nombre"],
                                  style={"marginLeft": "9px"})
                    ],
                    href=item["ruta"],
                    className="sidebar-link",
                    )
                )
            else:
                items.append(
                    html.Div([
                        html.I(className=item["icono"],
                               style={"opacity": "0.4"}),
                        html.Span(item["nombre"],
                                  style={"marginLeft": "9px", "opacity": "0.4"}),
                        html.Span("🔒",
                                  style={"marginLeft": "auto", "fontSize": "10px",
                                         "opacity": "0.4"}),
                    ],
                    className="sidebar-link",
                    style={"cursor": "not-allowed"},
                    )
                )

    return html.Div(items, id="sidebar", className="aqua-sidebar")


def sidebar_callbacks(app):

    @app.callback(
        Output("sidebar", "style"),
        Output("page-content", "style"),
        Input("btn-hamburguesa", "n_clicks"),
        prevent_initial_call=True
    )
    def toggle_sidebar(n_clicks):
        if n_clicks and n_clicks % 2 == 1:
            return (
                {"left": "-220px"},
                {"marginTop": "56px", "marginLeft": "0",
                 "padding": "18px 20px", "transition": "margin-left 0.28s ease"}
            )
        return (
            {"left": "0"},
            {"marginTop": "56px", "marginLeft": "220px",
             "padding": "18px 20px", "transition": "margin-left 0.28s ease"}
        )
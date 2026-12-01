# C:\Aquacore_Dash\app1\pages\home.py
import dash
from dash import html, dcc
import dash_bootstrap_components as dbc

dash.register_page(__name__, path='/', name='Inicio')

MODULOS = [
    {
        "nombre": "Corridas",
        "descripcion": "Gestión de corridas y procesos",
        "icono": "fas fa-upload",
        "ruta": "/corridas",
        "activo": True
    },
    {
        "nombre": "Control de Costos",
        "descripcion": "Seguimiento, control, análisis y proyecciones de costos",
        "icono": "fas fa-chart-line",
        "ruta": "/control-costos",
        "activo": True
    },
    {
        "nombre": "Gestión de Datos",
        "descripcion": "Carga de datos y gestión de la base de datos",
        "icono": "fas fa-database",
        "ruta": "/gestion-datos",
        "activo": True
    },
    {
        "nombre": "Cuentas por Pagar",
        "descripcion": "Seguimiento de datos e información financiera",
        "icono": "fas fa-money-check-alt",
        "ruta": "/cuentas-pagar",
        "activo": False
    },
    {
        "nombre": "Compras",
        "descripcion": "Detalle de las compras y gastos de la empresa",
        "icono": "fas fa-file-invoice",
        "ruta": "/kardex",
        "activo": False
    },
]


def _crear_card(modulo):
    if modulo["activo"]:
        return dbc.Col(
            dcc.Link(
                dbc.Card([
                    dbc.CardBody([
                        html.I(className=f"{modulo['icono']} fa-3x mb-3",
                               style={"color": "var(--color-accent-light)"}),
                        html.H5(modulo["nombre"],
                                style={"color": "var(--color-text-primary)",
                                       "fontWeight": "600"}),
                        html.P(modulo["descripcion"],
                               style={"color": "var(--color-text-secondary)",
                                      "fontSize": "12px"}),
                    ], className="text-center py-4")
                ], style={
                    "background": "var(--color-background-card)",
                    "border": "1px solid var(--color-border-primary)",
                    "borderRadius": "var(--border-radius-lg)",
                    "cursor": "pointer",
                    "transition": "border-color 0.2s",
                }),
                href=modulo["ruta"],
                style={"textDecoration": "none"}
            ),
            md=4, className="mb-4"
        )
    else:
        return dbc.Col(
            dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.I(className=f"{modulo['icono']} fa-3x mb-3",
                               style={"color": "var(--color-text-muted)"}),
                        html.Span("🔒", style={"fontSize": "14px",
                                               "marginLeft": "8px",
                                               "verticalAlign": "top"}),
                    ]),
                    html.H5(modulo["nombre"],
                            style={"color": "var(--color-text-muted)",
                                   "fontWeight": "600"}),
                    html.P(modulo["descripcion"],
                           style={"color": "var(--color-text-muted)",
                                  "fontSize": "12px"}),
                    html.Span("Próximamente",
                              style={"fontSize": "10px",
                                     "background": "var(--color-background-tertiary)",
                                     "color": "var(--color-text-tertiary)",
                                     "padding": "2px 8px",
                                     "borderRadius": "10px"}),
                ], className="text-center py-4")
            ], style={
                "background": "var(--color-background-secondary)",
                "border": "1px solid var(--color-border-tertiary)",
                "borderRadius": "var(--border-radius-lg)",
                "opacity": "0.6",
                "cursor": "not-allowed",
            }),
            md=4, className="mb-4"
        )


def layout():
    return dbc.Container([
        dbc.Row([
            _crear_card(modulo) for modulo in MODULOS
        ], className="mb-4"),

        dbc.Alert([
            html.I(className="fas fa-info-circle me-2"),
            "Sistema activo y funcionando correctamente"
        ], color="info", className="mb-0",
           style={"background": "var(--color-background-card)",
                  "border": "1px solid var(--color-accent-primary)",
                  "color": "var(--color-text-secondary)"})
    ], fluid=True, className="py-4")
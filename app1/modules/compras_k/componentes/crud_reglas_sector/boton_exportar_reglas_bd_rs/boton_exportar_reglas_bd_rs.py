# modules/compras_k/componentes/crud_reglas_sector/boton_exportar_reglas_bd_rs/boton_exportar_reglas_bd_rs.py
import base64
from dash import html, dcc, Input, Output
import dash_bootstrap_components as dbc
from modules.compras_k.componentes.crud_reglas_sector.boton_exportar_reglas_bd_rs.orquestador_exportar_reglas_bd_rs import MODO_SERVIDOR


def boton_exportar_reglas_bd_rs_layout(prefijo=""):
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-file-excel me-2"), "Exportar Reglas"
        ], id=f"{prefijo}btn-exportar-reglas-bd-rs", color="success", n_clicks=0),

        dcc.Download(id=f"{prefijo}download-reglas-bd-rs"),

        dcc.Loading(
            type="circle", fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-exportar-reglas-bd-rs-output")
        ),

        dbc.Popover([
            dbc.PopoverHeader(html.Div([
                html.Span("Exportar Reglas Sector"),
                dbc.Button("x", id=f"{prefijo}btn-cerrar-popover-reglas-bd-rs",
                           color="link", style={"float": "right", "textDecoration": "none"})
            ])),
            dbc.PopoverBody(id=f"{prefijo}popover-exportar-reglas-bd-rs-body"),
        ],
            id=f"{prefijo}popover-exportar-reglas-bd-rs",
            target=f"{prefijo}btn-exportar-reglas-bd-rs",
            placement="bottom",
            is_open=False,
        ),
    ], style={"display": "inline-block"})


def boton_exportar_reglas_bd_rs_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}popover-exportar-reglas-bd-rs-body", "children"),
        Output(f"{prefijo}popover-exportar-reglas-bd-rs", "is_open"),
        Output(f"{prefijo}loading-exportar-reglas-bd-rs-output", "children"),
        Output(f"{prefijo}download-reglas-bd-rs", "data"),
        Input(f"{prefijo}btn-exportar-reglas-bd-rs", "n_clicks"),
        prevent_initial_call=True
    )
    def exportar(n):
        if not n:
            return "", False, "", None
        try:
            resultado = orquestador.ejecutar()
            if MODO_SERVIDOR:
                contenido = base64.b64encode(resultado["bytes"]).decode()
                body = dbc.Alert("Exportacion completada - descargando...",
                                 color="success", className="mb-0")
                return body, True, "", {
                    "content": contenido,
                    "filename": resultado["nombre"],
                    "base64": True,
                    "type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                }
            else:
                body = html.Div([
                    dbc.Alert("Exportacion completada", color="success", className="mb-2"),
                    html.Pre(resultado, style={
                        "whiteSpace": "pre-wrap", "wordBreak": "break-all",
                        "backgroundColor": "#f8f9fa",
                        "border": "1px solid #dee2e6",
                        "borderRadius": "6px", "padding": "8px",
                        "maxHeight": "140px", "overflowY": "auto"
                    })
                ])
                return body, True, "", None
        except Exception as e:
            return dbc.Alert(f"Error: {str(e)}", color="danger", className="mb-0"), True, "", None

    @app.callback(
        Output(f"{prefijo}popover-exportar-reglas-bd-rs", "is_open", allow_duplicate=True),
        Input(f"{prefijo}btn-cerrar-popover-reglas-bd-rs", "n_clicks"),
        prevent_initial_call=True
    )
    def cerrar(n):
        return False
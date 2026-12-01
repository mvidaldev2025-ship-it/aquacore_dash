# modules/compras_k/componentes/dashboard_reporte/boton_exportar_reporte/boton_exportar_reporte.py
import base64
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
from modules.compras_k.componentes.dashboard_reporte.boton_exportar_reporte.exportador_reporte_k import MODO_SERVIDOR


def boton_exportar_reporte_layout(prefijo=""):
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-file-excel me-2"), "Descargar Excel"
        ], id=f"{prefijo}ber-btn-exportar", color="success", n_clicks=0),

        dcc.Download(id=f"{prefijo}ber-download"),

        dcc.Loading(
            id=f"{prefijo}ber-loading", type="circle", fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}ber-loading-output")
        ),

        dbc.Popover([
            dbc.PopoverHeader(html.Div([
                html.Span("Exportacion"),
                dbc.Button("x", id=f"{prefijo}ber-btn-cerrar-popover",
                           color="link", style={"float": "right", "textDecoration": "none"})
            ])),
            dbc.PopoverBody(id=f"{prefijo}ber-popover-body"),
        ],
            id=f"{prefijo}ber-popover",
            target=f"{prefijo}ber-btn-exportar",
            placement="bottom",
            is_open=False,
        ),
    ], style={"display": "inline-block"})


def boton_exportar_reporte_callbacks(app, prefijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}ber-popover-body", "children"),
        Output(f"{prefijo}ber-popover", "is_open"),
        Output(f"{prefijo}ber-loading-output", "children"),
        Output(f"{prefijo}ber-download", "data"),
        Input(f"{prefijo}ber-btn-exportar", "n_clicks"),
        State(f"{prefijo}bc-store-resultado", "data"),
        State(f"{prefijo}fe-store-empresas", "data"),
        State(f"{prefijo}fs-store-sectores", "data"),    # ← nuevo
        State(f"{prefijo}ff-store-fechas", "data"),
        prevent_initial_call=True
    )
    def exportar(n, resultado, empresas_store, sectores_store, fechas_store):
        if not n:
            return "", False, "", None
        if not resultado:
            body = dbc.Alert("Primero consulta el reporte.", color="warning", className="mb-0")
            return body, True, "", None
        try:
            empresas = (empresas_store or {}).get("empresas", [])
            sectores = (sectores_store or {}).get("sectores", [])    # ← nuevo
            fecha_desde = (fechas_store or {}).get("fecha_desde")
            fecha_hasta = (fechas_store or {}).get("fecha_hasta")

            res = orquestador.ejecutar(
                resultado=resultado,
                empresas=empresas,
                sectores=sectores,    # ← nuevo
                fecha_desde=fecha_desde,
                fecha_hasta=fecha_hasta,
            )

            if MODO_SERVIDOR:
                contenido = base64.b64encode(res["bytes"]).decode()
                body = dbc.Alert("Exportacion completada - descargando...",
                                 color="success", className="mb-0")
                return body, True, "", {
                    "content": contenido,
                    "filename": res["nombre"],
                    "base64": True,
                    "type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                }
            else:
                body = html.Div([
                    dbc.Alert("Exportacion completada", color="success", className="mb-2"),
                    html.Pre(res, style={
                        "whiteSpace": "pre-wrap", "wordBreak": "break-all",
                        "backgroundColor": "#f8f9fa",
                        "border": "1px solid #dee2e6",
                        "borderRadius": "6px", "padding": "8px",
                        "marginTop": "6px", "maxHeight": "140px",
                        "overflowY": "auto"
                    })
                ])
                return body, True, "", None

        except Exception as e:
            body = dbc.Alert(f"Error: {str(e)}", color="danger", className="mb-0")
            return body, True, "", None

    @app.callback(
        Output(f"{prefijo}ber-popover", "is_open", allow_duplicate=True),
        Input(f"{prefijo}ber-btn-cerrar-popover", "n_clicks"),
        prevent_initial_call=True
    )
    def cerrar_popover(n):
        return False
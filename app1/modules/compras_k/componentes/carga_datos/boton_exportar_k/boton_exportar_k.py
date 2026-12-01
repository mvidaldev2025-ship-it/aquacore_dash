# modules/compras_k/componentes/carga_datos/boton_exportar_k/boton_exportar_k.py
import base64
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
from modules.compras_k.componentes.carga_datos.boton_exportar_k.exportador_kardex import MODO_SERVIDOR


def boton_exportar_k_layout(prefijo=""):
    return html.Div([

        dbc.Button([
            html.I(className="fas fa-file-excel me-2"),
            "Exportar Excel"
        ], id=f"{prefijo}btn-exportar-k", color="success", n_clicks=0),

        dcc.Download(id=f"{prefijo}download-exportar-k"),

        dcc.Loading(
            id=f"{prefijo}loading-exportar-k",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-exportar-k-output")
        ),

        dbc.Popover([
            dbc.PopoverHeader(
                html.Div([
                    html.Span("Exportacion"),
                    dbc.Button("x", id=f"{prefijo}btn-cerrar-popover-k",
                               color="link",
                               style={"float": "right", "textDecoration": "none"})
                ])
            ),
            dbc.PopoverBody(id=f"{prefijo}popover-exportar-k-body"),
        ],
            id=f"{prefijo}popover-exportar-k",
            target=f"{prefijo}btn-exportar-k",
            placement="bottom",
            is_open=False,
        ),

    ], style={"display": "inline-block"})


def boton_exportar_k_callbacks(
        app,
        prefijo="",
        orquestador=None,
        store_editado_id=None,
        store_selected_id=None,
        store_meta_id=None
        ):

    @app.callback(
        Output(f"{prefijo}popover-exportar-k-body", "children"),
        Output(f"{prefijo}popover-exportar-k", "is_open"),
        Output(f"{prefijo}loading-exportar-k-output", "children"),
        Output(f"{prefijo}download-exportar-k", "data"),
        Input(f"{prefijo}btn-exportar-k", "n_clicks"),
        State(store_editado_id, "data"),
        State(store_selected_id, "data"),
        State(store_meta_id, "data"),
        prevent_initial_call=True
    )
    def exportar(n, editado, selected, meta):
        if not n:
            return "", False, "", None
        try:
            resultado = orquestador.ejecutar(
                editado_records=editado or [],
                selected_ids=selected or [],
                meta=meta or {}
            )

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
                        "marginTop": "6px", "maxHeight": "140px",
                        "overflowY": "auto"
                    })
                ])
                return body, True, "", None

        except Exception as e:
            body = dbc.Alert(f"Error: {str(e)}", color="danger", className="mb-0")
            return body, True, "", None

    @app.callback(
        Output(f"{prefijo}popover-exportar-k", "is_open", allow_duplicate=True),
        Input(f"{prefijo}btn-cerrar-popover-k", "n_clicks"),
        prevent_initial_call=True
    )
    def cerrar_popover(n):
        return False
# components/boton_exportar.py
import base64
import dash
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
from modules.corridas.exportador_corridas import MODO_SERVIDOR


def boton_exportar_layout(prefijo=""):
    """
    Componente reutilizable para exportar datos del grid a Excel.
    
    Parámetros:
    -----------
    prefijo : str
        Prefijo único para los IDs — ej: "corridas-", "pescas-"
    """
    return html.Div([
        # BOTÓN PRINCIPAL
        dbc.Button([
            html.I(className="fas fa-file-excel me-2"),
            "Exportar Excel"
        ],
            id=f"{prefijo}btn-exportar",
            color="success",
            n_clicks=0
        ),

        # DESCARGA (solo activo en modo servidor)
        dcc.Download(id=f"{prefijo}download-exportar"),

        # SPINNER FULLSCREEN
        dcc.Loading(
            id=f"{prefijo}loading-exportar",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-exportar-output")
        ),

        # POPOVER resultado
        dbc.Popover([
            dbc.PopoverHeader(
                html.Div([
                    html.Span("Exportación"),
                    dbc.Button(
                        "×",
                        id=f"{prefijo}btn-cerrar-popover",
                        color="link",
                        style={"float": "right", "textDecoration": "none"}
                    )
                ])
            ),
            dbc.PopoverBody(id=f"{prefijo}popover-exportar-body"),
        ],
            id=f"{prefijo}popover-exportar",
            target=f"{prefijo}btn-exportar",
            placement="bottom",
            is_open=False,
        ),

    ], style={"display": "inline-block"})


def boton_exportar_callbacks(
    app,
    prefijo="",
    orquestador=None,
    store_editado_id=None,
    store_selected_id=None,
    store_meta_id=None
):
    # CALLBACK 1 — Exportar
    @app.callback(
        Output(f"{prefijo}popover-exportar-body", "children"),
        Output(f"{prefijo}popover-exportar", "is_open"),
        Output(f"{prefijo}loading-exportar-output", "children"),
        Output(f"{prefijo}download-exportar", "data"),
        Input(f"{prefijo}btn-exportar", "n_clicks"),
        State(store_editado_id, "data"),
        State(store_selected_id, "data"),
        State(store_meta_id, "data"),
        prevent_initial_call=True
    )
    def exportar(n, editado, selected, meta):
        if not n:
            return "", False, "", None

        if orquestador is None:
            body = dbc.Alert("No hay orquestador configurado.",
                             color="danger", className="mb-0")
            return body, True, "", None

        try:
            resultado = orquestador.ejecutar(
                editado_records=editado or [],
                selected_ids=selected or [],
                meta=meta or {}
            )

            if MODO_SERVIDOR:
                # --- MODO SERVIDOR: descarga por navegador ---
                contenido = base64.b64encode(resultado["bytes"]).decode()
                nombre = resultado["nombre"]
                body = dbc.Alert("✓ Exportación completada — descargando...",
                                 color="success", className="mb-0")
                download_data = {
                    "content": contenido,
                    "filename": nombre,
                    "base64": True,
                    "type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                }
                return body, True, "", download_data

            else:
                # --- MODO LOCAL: muestra ruta en popover ---
                ruta = resultado
                body = html.Div([
                    dbc.Alert("✓ Exportación completada",
                              color="success", className="mb-2"),
                    html.Div("Ruta:", className="fw-bold"),
                    html.Pre(ruta, style={
                        "whiteSpace": "pre-wrap",
                        "wordBreak": "break-all",
                        "backgroundColor": "#f8f9fa",
                        "border": "1px solid #dee2e6",
                        "borderRadius": "6px",
                        "padding": "8px",
                        "marginTop": "6px",
                        "maxHeight": "140px",
                        "overflowY": "auto"
                    })
                ])
                return body, True, "", None

        except Exception as e:
            body = dbc.Alert(f"Error: {str(e)}",
                             color="danger", className="mb-0")
            return body, True, "", None

    # CALLBACK 2 — Cerrar popover
    @app.callback(
        Output(f"{prefijo}popover-exportar", "is_open", allow_duplicate=True),
        Input(f"{prefijo}btn-cerrar-popover", "n_clicks"),
        prevent_initial_call=True
    )
    def cerrar_popover(n):
        return False

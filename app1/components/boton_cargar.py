# components/boton_cargar.py
import dash
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import base64
import io
import openpyxl


def boton_cargar_layout(
    prefijo="",
    multiple=True,
    mostrar_switch_visibles=True,
    mostrar_switch_primera=False,
    mostrar_checklist=True
):
    return html.Div([
        # BOTÓN PRINCIPAL
        dbc.Button([
            html.I(className="fas fa-upload me-2"),
            "Cargar Datos"
        ], id=f"{prefijo}btn-cargar", color="primary", n_clicks=0),

        # SPINNER FULLSCREEN
        dcc.Loading(
            id=f"{prefijo}loading-cargar",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-cargar-output")
        ),

        # MODAL 1 — UPLOAD
        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-cloud-upload-alt me-2"),
                html.H4("Subir Archivo" if not multiple else "Subir Archivos")
            ]),
            dbc.ModalBody([
                dcc.Upload(
                    id=f"{prefijo}upload-excel",
                    multiple=multiple,
                    children=html.Div([
                        html.I(className="fas fa-file-excel fa-3x mb-3"),
                        html.H5("Arrastra o selecciona el archivo"),
                        html.P("Carga el Excel a procesar",
                               className="text-muted")
                    ], className="text-center",
                       style={"height": "150px", "display": "flex",
                              "flexDirection": "column",
                              "justifyContent": "center",
                              "alignItems": "center",
                              "pointerEvents": "none"}),
                    style={
                        "width": "100%", "height": "150px",
                        "borderWidth": "2px", "borderStyle": "dashed",
                        "borderRadius": "10px", "borderColor": "#6c757d",
                        "textAlign": "center", "margin": "10px 0",
                        "backgroundColor": "#f8f9fa", "cursor": "pointer"
                    }
                ),
                html.Div(id=f"{prefijo}upload-feedback",
                         style={"marginTop": "10px"})
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-upload",
                           color="secondary", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-check me-2"), "Aceptar"
                ], id=f"{prefijo}btn-ok-upload",
                   color="primary", disabled=True)
            ])
        ], id=f"{prefijo}modal-upload", is_open=False, size="lg"),

        # MODAL 2 — HOJAS
        dbc.Modal([
            dbc.ModalHeader("Selecciona las hojas a procesar"),
            dbc.ModalBody([
                # Switch hojas visibles
                dbc.Switch(
                    id=f"{prefijo}switch-visibles",
                    label="Mostrar solo hojas visibles",
                    value=False,
                    className="mb-2",
                    style={"display": "block" if mostrar_switch_visibles else "none"}
                ),
                # Switch primera hoja
                dbc.Switch(
                    id=f"{prefijo}switch-primera",
                    label="Solo primera hoja",
                    value=False,
                    className="mb-2",
                    style={"display": "block" if mostrar_switch_primera else "none"}
                ),
                # Checklist hojas
                html.Div(
                    dcc.Checklist(
                        id=f"{prefijo}checklist-hojas",
                        options=[],
                        value=[],
                        labelStyle={"display": "block", "marginBottom": "5px"}
                    ),
                    style={
                        "display": "block" if mostrar_checklist else "none",
                        "maxHeight": "300px",
                        "overflowY": "auto",
                        "padding": "10px",
                        "border": "1px solid #dee2e6",
                        "borderRadius": "6px"
                    }
                )
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-hojas",
                           color="secondary", className="me-2"),
                dbc.Button("Ejecutar", id=f"{prefijo}btn-ejecutar",
                           color="success")
            ])
        ], id=f"{prefijo}modal-hojas", is_open=False, size="lg"),

        # STORES
        dcc.Store(id=f"{prefijo}store-excel"),
        dcc.Store(id=f"{prefijo}store-hojas"),
        dcc.Store(id=f"{prefijo}store-hojas-visibles"),
        dcc.Store(id=f"{prefijo}store-resultado"),
        dcc.Store(id=f"{prefijo}store-completo"),
        dcc.Store(id=f"{prefijo}store-meta"),
        dcc.Store(id=f"{prefijo}trigger-proceso"),

    ], style={"display": "inline-block"})


def boton_cargar_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Controlar modales
    @app.callback(
        Output(f"{prefijo}modal-upload", "is_open"),
        Output(f"{prefijo}modal-hojas", "is_open"),
        Output(f"{prefijo}store-excel", "data"),
        Output(f"{prefijo}store-hojas", "data"),
        Output(f"{prefijo}store-hojas-visibles", "data"),
        Output(f"{prefijo}checklist-hojas", "options"),
        Output(f"{prefijo}checklist-hojas", "value"),
        Output(f"{prefijo}btn-ok-upload", "disabled"),
        Output(f"{prefijo}upload-feedback", "children"),
        Output(f"{prefijo}upload-excel", "contents"),
        Output(f"{prefijo}trigger-proceso", "data"),
        Input(f"{prefijo}btn-cargar", "n_clicks"),
        Input(f"{prefijo}btn-ok-upload", "n_clicks"),
        Input(f"{prefijo}btn-ejecutar", "n_clicks"),
        Input(f"{prefijo}btn-can-upload", "n_clicks"),
        Input(f"{prefijo}btn-can-hojas", "n_clicks"),
        Input(f"{prefijo}upload-excel", "contents"),
        State(f"{prefijo}upload-excel", "filename"),
        State(f"{prefijo}checklist-hojas", "value"),
        State(f"{prefijo}store-excel", "data"),
        State(f"{prefijo}store-hojas", "data"),
        State(f"{prefijo}modal-upload", "is_open"),
        State(f"{prefijo}modal-hojas", "is_open"),
        State(f"{prefijo}switch-visibles", "value"),
        State(f"{prefijo}store-hojas-visibles", "data"),
        prevent_initial_call=True
    )
    def controlar_modales(n_cargar, n_ok1, n_ejecutar, n_can1, n_can2,
                          contents, filename, hojas_sel,
                          excel_data, hojas_disp, modal1_open, modal2_open,
                          solo_visibles, hojas_visibles_data):

        triggered = callback_context.triggered_id

        m1_open = modal1_open
        m2_open = modal2_open
        excel = excel_data
        hojas = hojas_disp
        hojas_visibles = hojas_visibles_data
        opciones = dash.no_update
        valores = dash.no_update
        btn_disabled = dash.no_update
        feedback = dash.no_update
        reset_upload = dash.no_update
        trigger_proceso = dash.no_update

        if triggered == f"{prefijo}btn-cargar":
            m1_open = True
            m2_open = False
            excel = None
            hojas = None
            reset_upload = None
            btn_disabled = True
            feedback = ""
            hojas_visibles = None
            opciones = []
            valores = []

        elif triggered == f"{prefijo}upload-excel":
            if contents:
                try:
                    # Si es lista toma el primero, si es string lo usa directo
                    c = contents[0] if isinstance(contents, list) else contents
                    f = filename[0] if isinstance(filename, list) else filename
                    _, content_string = c.split(",")
                    decoded = base64.b64decode(content_string)
                    wb = openpyxl.load_workbook(
                        io.BytesIO(decoded), read_only=True, data_only=True)
                    hojas = wb.sheetnames
                    hojas_visibles = [
                        ws.title for ws in wb.worksheets
                        if getattr(ws, "sheet_state", "visible") == "visible"
                    ]
                    wb.close()
                    excel = contents
                    btn_disabled = False
                    feedback = html.Span(f"✓ {f}", style={"color": "green"})
                except Exception as e:
                    feedback = html.Span(f"Error: {str(e)}",
                                        style={"color": "red"})
                    btn_disabled = True

        elif triggered == f"{prefijo}btn-ok-upload":
            if excel_data and hojas_disp:
                m1_open = False
                m2_open = True
                lista = hojas_visibles if solo_visibles else hojas_disp
                lista = lista or hojas_disp or []
                opciones = [{"label": h, "value": h} for h in lista]
                valores = lista

        elif triggered == f"{prefijo}btn-can-upload":
            m1_open = False
            excel = None
            hojas = None
            feedback = ""
            btn_disabled = True
            reset_upload = None
            opciones = []
            valores = []

        elif triggered == f"{prefijo}btn-ejecutar":
            if excel and hojas_sel:
                m2_open = False
                trigger_proceso = {"excel": excel, "hojas": hojas_sel}

        elif triggered == f"{prefijo}btn-can-hojas":
            m2_open = False
            opciones = []
            valores = []

        return (m1_open, m2_open, excel, hojas, hojas_visibles,
                opciones, valores, btn_disabled, feedback,
                reset_upload, trigger_proceso)

    # CALLBACK 2 — Switch hojas visibles
    @app.callback(
        Output(f"{prefijo}checklist-hojas", "options",
               allow_duplicate=True),
        Output(f"{prefijo}checklist-hojas", "value",
               allow_duplicate=True),
        Input(f"{prefijo}switch-visibles", "value"),
        State(f"{prefijo}store-hojas", "data"),
        State(f"{prefijo}store-hojas-visibles", "data"),
        prevent_initial_call=True
    )
    def toggle_visibles(solo_visibles, hojas_todas, hojas_visibles):
        lista = hojas_visibles if solo_visibles else hojas_todas
        lista = lista or hojas_todas or []
        opts = [{"label": h, "value": h} for h in lista]
        return opts, lista

    # CALLBACK 3 — Ejecutar ETL
    @app.callback(
        Output(f"{prefijo}store-resultado", "data"),
        Output(f"{prefijo}store-completo", "data"),
        Output(f"{prefijo}store-meta", "data"),
        Output(f"{prefijo}store-excel", "data", allow_duplicate=True),
        Output(f"{prefijo}store-hojas", "data", allow_duplicate=True),
        Output(f"{prefijo}upload-excel", "contents", allow_duplicate=True),
        Output(f"{prefijo}upload-feedback", "children", allow_duplicate=True),
        Output(f"{prefijo}btn-ok-upload", "disabled", allow_duplicate=True),
        Output(f"{prefijo}loading-cargar-output", "children"),
        Input(f"{prefijo}trigger-proceso", "data"),
        State(f"{prefijo}upload-excel", "filename"),
        prevent_initial_call=True
    )
    def ejecutar_etl(trigger_data, filename):
        if not trigger_data:
            return (dash.no_update,) * 9

        try:
            if orquestador is None:
                raise ValueError("No hay orquestador configurado")

            df = orquestador.ejecutar(
                contents=trigger_data["excel"],
                hojas_seleccionadas=trigger_data["hojas"]
            )
            records = df.to_dict("records")
            records = [{**r, "__row_id": i} for i, r in enumerate(records)]
            meta = {
                "filename": filename,
                "hojas": trigger_data.get("hojas", [])
            }
            return records, records, meta, None, None, None, "", True, "✓ Completado"

        except Exception as e:
            return (dash.no_update, dash.no_update, dash.no_update,
                    dash.no_update, dash.no_update, dash.no_update,
                    html.Span(f"Error: {str(e)}", style={"color": "red"}),
                    dash.no_update, f"Error: {str(e)}")
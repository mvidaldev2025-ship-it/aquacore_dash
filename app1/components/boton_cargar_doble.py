import dash
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import base64
import io
import openpyxl


def boton_cargar_doble_layout(prefijo=""):
    return html.Div([
        # BOTÓN PRINCIPAL
        dbc.Button([
            html.I(className="fas fa-upload me-2"),
            "Cargar Plantilla"
        ], id=f"{prefijo}btn-cargar-doble", color="primary", n_clicks=0),

        # SPINNER FULLSCREEN
        dcc.Loading(
            id=f"{prefijo}loading-doble",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-doble-output")
        ),

        # MODAL 1 — UPLOADS
        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-cloud-upload-alt me-2"),
                html.H4("Cargar archivos")
            ]),
            dbc.ModalBody([
                dbc.Row([
                    # Upload A
                    dbc.Col([
                        html.Label("Plantilla destino (A)", className="fw-bold mb-2"),
                        dcc.Upload(
                            id=f"{prefijo}upload-a",
                            multiple=False,
                            children=html.Div([
                                html.I(className="fas fa-file-excel fa-2x mb-2"),
                                html.P("Arrastra o selecciona la plantilla",
                                       className="text-muted small")
                            ], className="text-center",
                               style={"height": "120px", "display": "flex",
                                      "flexDirection": "column",
                                      "justifyContent": "center",
                                      "alignItems": "center",
                                      "pointerEvents": "none"}),
                            style={
                                "width": "100%", "height": "120px",
                                "borderWidth": "2px", "borderStyle": "dashed",
                                "borderRadius": "10px", "borderColor": "#6c757d",
                                "backgroundColor": "#f8f9fa", "cursor": "pointer"
                            }
                        ),
                        html.Div(id=f"{prefijo}feedback-a", style={"marginTop": "8px"})
                    ], width=6),

                    # Upload B
                    dbc.Col([
                        html.Label("Reporte costos (B)", className="fw-bold mb-2"),
                        dcc.Upload(
                            id=f"{prefijo}upload-b",
                            multiple=False,
                            children=html.Div([
                                html.I(className="fas fa-file-excel fa-2x mb-2"),
                                html.P("Arrastra o selecciona el reporte",
                                       className="text-muted small")
                            ], className="text-center",
                               style={"height": "120px", "display": "flex",
                                      "flexDirection": "column",
                                      "justifyContent": "center",
                                      "alignItems": "center",
                                      "pointerEvents": "none"}),
                            style={
                                "width": "100%", "height": "120px",
                                "borderWidth": "2px", "borderStyle": "dashed",
                                "borderRadius": "10px", "borderColor": "#6c757d",
                                "backgroundColor": "#f8f9fa", "cursor": "pointer"
                            }
                        ),
                        html.Div(id=f"{prefijo}feedback-b", style={"marginTop": "8px"})
                    ], width=6),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-upload-doble",
                           color="secondary", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-check me-2"), "Cargar Hojas"
                ], id=f"{prefijo}btn-ok-upload-doble", color="primary", disabled=True)
            ])
        ], id=f"{prefijo}modal-upload-doble", is_open=False, size="lg"),

        # MODAL 2 — HOJAS
        dbc.Modal([
            dbc.ModalHeader("Selecciona las hojas a procesar"),
            dbc.ModalBody([
                dbc.Switch(
                    id=f"{prefijo}switch-visibles-doble",
                    label="Mostrar solo hojas visibles",
                    value=False,
                    className="mb-3"
                    ),
                dbc.Row([
                    # Hojas A
                    dbc.Col([
                        html.Div([
                            html.Label("Hojas plantilla (A)", className="fw-bold"),
                            dbc.Checkbox(
                                id=f"{prefijo}btn-sel-todo-a",
                                label="Seleccionar",
                                value=True,
                                className="ms-3"
                            ),
                            ], className="d-flex align-items-center mb-2"),
                        html.Div(
                            dcc.Checklist(
                                id=f"{prefijo}checklist-hojas-a",
                                options=[],
                                value=[],
                                labelStyle={"display": "block", "marginBottom": "5px"}
                             ),
                            style={
                                "maxHeight": "500px",
                                "overflowY": "auto",
                                "padding": "10px",
                                "border": "1px solid #dee2e6",
                                "borderRadius": "6px"
                                }
  
                            )
                        ], width=6),
                    # Hojas B
                    dbc.Col([
                        html.Div([
                            html.Label("Hojas reporte (B)", className="fw-bold"),
                            dbc.Checkbox(
                                id=f"{prefijo}btn-sel-todo-b",
                                label="Seleccionar",
                                value=True,
                                className="ms-3"
                            ),
                            ], className="d-flex align-items-center mb-2"),
                        html.Div(
                            dcc.Checklist(
                                id=f"{prefijo}checklist-hojas-b",
                                options=[],
                                value=[],
                                labelStyle={"display": "block", "marginBottom": "5px"}
                            ),
                            style={
                                "maxHeight": "500px",
                                "overflowY": "auto",
                                "padding": "10px",
                                "border": "1px solid #dee2e6",
                                "borderRadius": "6px"
                                }

                        )
                        ], width=6),
                    ])
                ],
                style={
                    "overflowY": "hidden", 
                    "maxHeight": "none"}
                ),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-hojas-doble",
                   color="secondary", className="me-2"),
                dbc.Button("Ejecutar", id=f"{prefijo}btn-ejecutar-doble",
                  color="success")
                ])
            ], id=f"{prefijo}modal-hojas-doble", is_open=False, size="lg"
                            ),
                        

        # DOWNLOAD
        dcc.Download(id=f"{prefijo}download-plantilla"),

        # STORES
        dcc.Store(id=f"{prefijo}store-excel-a"),
        dcc.Store(id=f"{prefijo}store-excel-b"),
        dcc.Store(id=f"{prefijo}store-hojas-a"),
        dcc.Store(id=f"{prefijo}store-hojas-b"),
        dcc.Store(id=f"{prefijo}store-hojas-visibles-a"),
        dcc.Store(id=f"{prefijo}store-hojas-visibles-b"),
        dcc.Store(id=f"{prefijo}trigger-proceso-doble"),

    ], style={"display": "inline-block"})


def boton_cargar_doble_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Controlar modales y uploads
    @app.callback(
        Output(f"{prefijo}modal-upload-doble", "is_open"),
        Output(f"{prefijo}modal-hojas-doble", "is_open"),
        Output(f"{prefijo}store-excel-a", "data"),
        Output(f"{prefijo}store-excel-b", "data"),
        Output(f"{prefijo}store-hojas-a", "data"),
        Output(f"{prefijo}store-hojas-b", "data"),
        Output(f"{prefijo}store-hojas-visibles-a", "data"),
        Output(f"{prefijo}store-hojas-visibles-b", "data"),
        Output(f"{prefijo}checklist-hojas-a", "options"),
        Output(f"{prefijo}checklist-hojas-a", "value"),
        Output(f"{prefijo}checklist-hojas-b", "options"),
        Output(f"{prefijo}checklist-hojas-b", "value"),
        Output(f"{prefijo}btn-ok-upload-doble", "disabled"),
        Output(f"{prefijo}feedback-a", "children"),
        Output(f"{prefijo}feedback-b", "children"),
        Output(f"{prefijo}upload-a", "contents"),
        Output(f"{prefijo}upload-b", "contents"),
        Output(f"{prefijo}trigger-proceso-doble", "data"),
        Input(f"{prefijo}btn-cargar-doble", "n_clicks"),
        Input(f"{prefijo}btn-ok-upload-doble", "n_clicks"),
        Input(f"{prefijo}btn-ejecutar-doble", "n_clicks"),
        Input(f"{prefijo}btn-can-upload-doble", "n_clicks"),
        Input(f"{prefijo}btn-can-hojas-doble", "n_clicks"),
        Input(f"{prefijo}upload-a", "contents"),
        Input(f"{prefijo}upload-b", "contents"),
        State(f"{prefijo}upload-a", "filename"),
        State(f"{prefijo}upload-b", "filename"),
        State(f"{prefijo}checklist-hojas-a", "value"),
        State(f"{prefijo}checklist-hojas-b", "value"),
        State(f"{prefijo}store-excel-a", "data"),
        State(f"{prefijo}store-excel-b", "data"),
        State(f"{prefijo}store-hojas-a", "data"),
        State(f"{prefijo}store-hojas-b", "data"),
        State(f"{prefijo}modal-upload-doble", "is_open"),
        State(f"{prefijo}modal-hojas-doble", "is_open"),
        State(f"{prefijo}switch-visibles-doble", "value"),
        State(f"{prefijo}store-hojas-visibles-a", "data"),
        State(f"{prefijo}store-hojas-visibles-b", "data"),
        prevent_initial_call=True
    )
    def controlar_modales(
            n_cargar, n_ok, n_ejecutar, n_can1, n_can2,
            contents_a, contents_b, filename_a, filename_b,
            hojas_sel_a, hojas_sel_b,
            excel_a, excel_b, hojas_a, hojas_b,
            m1_open, m2_open, solo_visibles,
            hojas_vis_a, hojas_vis_b):

        triggered = callback_context.triggered_id

        opts_a = dash.no_update
        vals_a = dash.no_update
        opts_b = dash.no_update
        vals_b = dash.no_update
        btn_disabled = dash.no_update
        fb_a = dash.no_update
        fb_b = dash.no_update
        reset_a = dash.no_update
        reset_b = dash.no_update
        trigger_proceso = dash.no_update

        if triggered == f"{prefijo}btn-cargar-doble":
            m1_open = True
            m2_open = False
            excel_a = None
            excel_b = None
            hojas_a = None
            hojas_b = None
            hojas_vis_a = None
            hojas_vis_b = None
            reset_a = None
            reset_b = None
            btn_disabled = True
            fb_a = ""
            fb_b = ""
            opts_a = []
            vals_a = []
            opts_b = []
            vals_b = []

        elif triggered == f"{prefijo}upload-a":
            if contents_a:
                try:
                    _, cs = contents_a.split(",")
                    wb = openpyxl.load_workbook(
                        io.BytesIO(base64.b64decode(cs)),
                        read_only=True, data_only=True)
                    hojas_a = wb.sheetnames
                    hojas_vis_a = [
                        ws.title for ws in wb.worksheets
                        if getattr(ws, "sheet_state", "visible") == "visible"
                    ]
                    wb.close()
                    excel_a = contents_a
                    fb_a = html.Span(f"✓ {filename_a}", style={"color": "green"})
                except Exception as e:
                    fb_a = html.Span(f"Error: {str(e)}", style={"color": "red"})
                    excel_a = None
            btn_disabled = not (excel_a and excel_b)

        elif triggered == f"{prefijo}upload-b":
            if contents_b:
                try:
                    _, cs = contents_b.split(",")
                    wb = openpyxl.load_workbook(
                        io.BytesIO(base64.b64decode(cs)),
                        read_only=True, data_only=True)
                    hojas_b = wb.sheetnames
                    hojas_vis_b = [
                        ws.title for ws in wb.worksheets
                        if getattr(ws, "sheet_state", "visible") == "visible"
                    ]
                    wb.close()
                    excel_b = contents_b
                    fb_b = html.Span(f"✓ {filename_b}", style={"color": "green"})
                except Exception as e:
                    fb_b = html.Span(f"Error: {str(e)}", style={"color": "red"})
                    excel_b = None
            btn_disabled = not (excel_a and excel_b)

        elif triggered == f"{prefijo}btn-ok-upload-doble":
            if excel_a and excel_b:
                m1_open = False
                m2_open = True
                lista_a = hojas_vis_a if solo_visibles else hojas_a
                lista_b = hojas_vis_b if solo_visibles else hojas_b
                lista_a = lista_a or hojas_a or []
                lista_b = lista_b or hojas_b or []
                opts_a = [{"label": h, "value": h} for h in lista_a]
                vals_a = lista_a
                opts_b = [{"label": h, "value": h} for h in lista_b]
                vals_b = lista_b

        elif triggered == f"{prefijo}btn-can-upload-doble":
            m1_open = False
            excel_a = None
            excel_b = None
            hojas_a = None
            hojas_b = None
            reset_a = None
            reset_b = None
            btn_disabled = True
            fb_a = ""
            fb_b = ""

        elif triggered == f"{prefijo}btn-ejecutar-doble":
            print("=== EJECUTAR PRESIONADO ===")
            print(f"excel_a tiene datos: {bool(excel_a)}")
            print(f"excel_b tiene datos: {bool(excel_b)}")
            print(f"hojas_sel_a: {hojas_sel_a}")
            print(f"hojas_sel_b: {hojas_sel_b}")
            
            if excel_a and excel_b and hojas_sel_a and hojas_sel_b:
                m2_open = False
                trigger_proceso = {
                    "excel_a": excel_a,
                    "excel_b": excel_b,
                    "hojas_a": hojas_sel_a,
                    "hojas_b": hojas_sel_b
                }

        elif triggered == f"{prefijo}btn-can-hojas-doble":
            m2_open = False
            opts_a = []
            vals_a = []
            opts_b = []
            vals_b = []

        return (m1_open, m2_open,
                excel_a, excel_b, hojas_a, hojas_b,
                hojas_vis_a, hojas_vis_b,
                opts_a, vals_a, opts_b, vals_b,
                btn_disabled, fb_a, fb_b,
                reset_a, reset_b, trigger_proceso)

    # CALLBACK 2 — Switch visibles aplica a ambas listas
    @app.callback(
        Output(f"{prefijo}checklist-hojas-a", "options", allow_duplicate=True),
        Output(f"{prefijo}checklist-hojas-a", "value", allow_duplicate=True),
        Output(f"{prefijo}checklist-hojas-b", "options", allow_duplicate=True),
        Output(f"{prefijo}checklist-hojas-b", "value", allow_duplicate=True),
        Input(f"{prefijo}switch-visibles-doble", "value"),
        State(f"{prefijo}store-hojas-a", "data"),
        State(f"{prefijo}store-hojas-b", "data"),
        State(f"{prefijo}store-hojas-visibles-a", "data"),
        State(f"{prefijo}store-hojas-visibles-b", "data"),
        prevent_initial_call=True
    )
    def toggle_visibles(solo_visibles, hojas_a, hojas_b, vis_a, vis_b):
        lista_a = vis_a if solo_visibles else hojas_a
        lista_b = vis_b if solo_visibles else hojas_b
        lista_a = lista_a or hojas_a or []
        lista_b = lista_b or hojas_b or []
        return (
            [{"label": h, "value": h} for h in lista_a], lista_a,
            [{"label": h, "value": h} for h in lista_b], lista_b
        )

    # CALLBACK 3 — Toggle seleccionar todo A
    @app.callback(
        Output(f"{prefijo}checklist-hojas-a", "value", allow_duplicate=True),
        Input(f"{prefijo}btn-sel-todo-a", "value"),
        State(f"{prefijo}checklist-hojas-a", "options"),
        prevent_initial_call=True
    )
    def toggle_sel_todo_a(checked, opciones):
        if not opciones:
            return dash.no_update
        todos = [o["value"] for o in opciones]
        return todos if checked else []



    # CALLBACK 4 — Toggle seleccionar todo B
    @app.callback(
       Output(f"{prefijo}checklist-hojas-b", "value", allow_duplicate=True),
       Input(f"{prefijo}btn-sel-todo-b", "value"),
       State(f"{prefijo}checklist-hojas-b", "options"),
       prevent_initial_call=True
    )
    def toggle_sel_todo_b(checked, opciones):
        if not opciones:
            return dash.no_update
        todos = [o["value"] for o in opciones]
        return todos if checked else []
    
    # CALLBACK 5 — Ejecutar ETL y descargar
    @app.callback(
        Output(f"{prefijo}download-plantilla", "data"),
        Output(f"{prefijo}loading-doble-output", "children"),
        Input(f"{prefijo}trigger-proceso-doble", "data"),
        prevent_initial_call=True
    )
    def ejecutar_etl(trigger_data):
        print("=== CALLBACK ETL DISPARADO ===")
        print(f"trigger_data: {bool(trigger_data)}")
        if not trigger_data:
            return dash.no_update, dash.no_update
        try:
            if orquestador is None:
                raise ValueError("No hay orquestador configurado")
                
            archivo_bytes, hojas_procesadas, hojas_omitidas = orquestador.ejecutar(
                contents_a=trigger_data["excel_a"],
                contents_b=trigger_data["excel_b"],
                hojas_a=trigger_data["hojas_a"],
                hojas_b=trigger_data["hojas_b"]
            )
            
            msg = f"✓ Procesadas: {', '.join(hojas_procesadas)}"
            if hojas_omitidas:
                msg += f" | Omitidas: {', '.join(hojas_omitidas)}"
                
            return (
                dcc.send_bytes(archivo_bytes, "plantilla_actualizada.xlsx"),
                msg
                )
        except Exception as e:
            print(f"ERROR ETL: {str(e)}")
            return dash.no_update, f"Error: {str(e)}"
    
    
    
    
    
    
    
    
    
    
    
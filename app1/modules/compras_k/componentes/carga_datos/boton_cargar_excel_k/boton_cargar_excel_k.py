# modules/compras_k/componentes/carga_datos/boton_cargar_excel_k/boton_cargar_excel_k.py
import dash
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import base64
import io
import fastexcel


def boton_cargar_excel_k_layout(prefijo=""):
    return html.Div([

        dbc.Button([
            html.I(className="fas fa-upload me-2"),
            "Cargar Datos"
        ], id=f"{prefijo}btn-cargar-k", color="primary", n_clicks=0),

        dcc.Loading(
            id=f"{prefijo}loading-cargar-k",
            type="circle",
            fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}loading-cargar-k-output")
        ),

        # MODAL 1 — UPLOAD
        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-cloud-upload-alt me-2"),
                html.H4("Subir Archivos Kardex")
            ]),
            dbc.ModalBody([
                dcc.Upload(
                    id=f"{prefijo}upload-excel-k",
                    multiple=True,
                    children=html.Div([
                        html.I(className="fas fa-file-excel fa-3x mb-3"),
                        html.H5("Arrastra o selecciona los archivos"),
                        html.P("Un Excel por empresa", className="text-muted")
                    ], className="text-center",
                       style={"height": "150px", "display": "flex",
                              "flexDirection": "column",
                              "justifyContent": "center",
                              "alignItems": "center",
                              "pointerEvents": "none"}),
                    style={
                        "width": "100%", "height": "150px",
                        "borderWidth": "2px", "borderStyle": "dashed",
                        "borderRadius": "8px", "cursor": "pointer"
                    }
                ),
                html.Div(id=f"{prefijo}upload-feedback-k",
                         className="mt-2", style={"fontSize": "13px"}),
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-upload-k",
                           color="secondary", className="me-2"),
                dbc.Button("Siguiente", id=f"{prefijo}btn-ok-upload-k",
                           color="primary", disabled=True)
            ])
        ], id=f"{prefijo}modal-upload-k", is_open=False, size="lg"),

        # MODAL 2 — HOJAS
        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-table me-2"),
                html.H4("Seleccionar Hojas")
            ]),
            dbc.ModalBody([
                html.P("Selecciona las hojas a procesar de cada archivo:",
                       style={"fontSize": "13px", "color": "var(--color-text-secondary)"}),
                html.Div(id=f"{prefijo}contenedor-hojas-k",
                         style={"maxHeight": "400px", "overflowY": "auto"})
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}btn-can-hojas-k",
                           color="secondary", className="me-2"),
                dbc.Button("Ejecutar", id=f"{prefijo}btn-ejecutar-k",
                           color="success")
            ])
        ], id=f"{prefijo}modal-hojas-k", is_open=False, size="lg"),

        # STORES
        dcc.Store(id=f"{prefijo}store-archivos-k"),
        #dcc.Store(id=f"{prefijo}store-resultado-k"),
        #dcc.Store(id=f"{prefijo}store-completo-k"),
        #dcc.Store(id=f"{prefijo}store-meta-k"),
        dcc.Store(id=f"{prefijo}trigger-proceso-k"),

    ], style={"display": "inline-block"})


def boton_cargar_excel_k_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Controlar modales y leer hojas
    @app.callback(
        Output(f"{prefijo}modal-upload-k", "is_open"),
        Output(f"{prefijo}modal-hojas-k", "is_open"),
        Output(f"{prefijo}store-archivos-k", "data"),
        Output(f"{prefijo}upload-feedback-k", "children"),
        Output(f"{prefijo}btn-ok-upload-k", "disabled"),
        Output(f"{prefijo}upload-excel-k", "contents"),
        Output(f"{prefijo}contenedor-hojas-k", "children"),
        Output(f"{prefijo}trigger-proceso-k", "data"),
        Input(f"{prefijo}btn-cargar-k", "n_clicks"),
        Input(f"{prefijo}btn-ok-upload-k", "n_clicks"),
        Input(f"{prefijo}btn-ejecutar-k", "n_clicks"),
        Input(f"{prefijo}btn-can-upload-k", "n_clicks"),
        Input(f"{prefijo}btn-can-hojas-k", "n_clicks"),
        Input(f"{prefijo}upload-excel-k", "contents"),
        State(f"{prefijo}upload-excel-k", "filename"),
        State(f"{prefijo}store-archivos-k", "data"),
        prevent_initial_call=True
    )
    def controlar_modales(n_cargar, n_ok, n_ejecutar, n_can1, n_can2,
                          contents, filenames, archivos_store):

        triggered = callback_context.triggered_id

        if triggered == f"{prefijo}btn-cargar-k":
            return True, False, None, "", True, None, [], dash.no_update

        elif triggered == f"{prefijo}upload-excel-k":
            if not contents:
                return dash.no_update, dash.no_update, dash.no_update, \
                       "", True, dash.no_update, dash.no_update, dash.no_update
            try:
                archivos = {}
                for c, f in zip(contents, filenames):
                    _, cs = c.split(",")
                    decoded = base64.b64decode(cs)
                    #wb = openpyxl.load_workbook(
                     #   io.BytesIO(decoded), read_only=True, data_only=True)
                    #archivos[f] = {
                     #   "content": c,
                      #  "hojas": wb.sheetnames
                    #}
                    #wb.close()
                    
                    reader = fastexcel.read_excel(decoded)
                    archivos[f] = {"content": c, "hojas": reader.sheet_names}

                nombres = ", ".join(archivos.keys())
                feedback = html.Span(
                    f"✓ {len(archivos)} archivo(s): {nombres}",
                    style={"color": "green", "fontSize": "12px"}
                )
                return dash.no_update, dash.no_update, archivos, \
                       feedback, False, dash.no_update, dash.no_update, dash.no_update

            except Exception as e:
                return dash.no_update, dash.no_update, dash.no_update, \
                       html.Span(f"Error: {str(e)}", style={"color": "red"}), \
                       True, dash.no_update, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}btn-ok-upload-k":
            if not archivos_store:
                return dash.no_update, dash.no_update, dash.no_update, \
                       dash.no_update, dash.no_update, dash.no_update, \
                       dash.no_update, dash.no_update
            # Armar checklist por archivo
            bloques = []
            for nombre_archivo, info in archivos_store.items():
                bloques.append(html.Div([
                    html.P(nombre_archivo,
                           style={"fontWeight": "500", "fontSize": "13px",
                                  "marginBottom": "4px",
                                  "borderLeft": "3px solid #185FA5",
                                  "paddingLeft": "8px"}),
                    dbc.Checklist(
                        id={"type": f"{prefijo}checklist-hojas-k", "index": nombre_archivo},
                        options=[{"label": h, "value": h} for h in info["hojas"]],
                        value=info["hojas"],
                        style={"fontSize": "12px", "marginLeft": "12px"}
                    )
                ], style={"marginBottom": "16px"}))

            return False, True, dash.no_update, dash.no_update, \
                   dash.no_update, dash.no_update, bloques, dash.no_update

        elif triggered == f"{prefijo}btn-ejecutar-k":
            return dash.no_update, dash.no_update, dash.no_update, \
                   dash.no_update, dash.no_update, dash.no_update, \
                   dash.no_update, {"ts": dash.callback_context.triggered[0]["value"]}

        elif triggered in [f"{prefijo}btn-can-upload-k", f"{prefijo}btn-can-hojas-k"]:
            return False, False, None, "", True, None, [], dash.no_update

        return (dash.no_update,) * 8

    # CALLBACK 2 — Ejecutar ETL
    @app.callback(
        Output(f"{prefijo}store-resultado-k", "data"),
        Output(f"{prefijo}store-completo-k", "data"),
        Output(f"{prefijo}store-meta-k", "data"),
        Output(f"{prefijo}modal-hojas-k", "is_open", allow_duplicate=True),
        Output(f"{prefijo}loading-cargar-k-output", "children"),
        Input(f"{prefijo}trigger-proceso-k", "data"),
        State(f"{prefijo}store-archivos-k", "data"),
        State({"type": f"{prefijo}checklist-hojas-k", "index": dash.ALL}, "value"),
        State({"type": f"{prefijo}checklist-hojas-k", "index": dash.ALL}, "id"),
        prevent_initial_call=True
    )
    def ejecutar_etl(trigger, archivos_store, hojas_values, hojas_ids):
        if not trigger or not archivos_store:
            return (dash.no_update,) * 5
        try:
            # Armar dict: {nombre_archivo: {content, hojas_seleccionadas}}
            hojas_por_archivo = {
                id_["index"]: vals
                for id_, vals in zip(hojas_ids, hojas_values)
            }
            seleccion = {}
            for nombre, info in archivos_store.items():
                seleccion[nombre] = {
                    "content": info["content"],
                    "hojas": hojas_por_archivo.get(nombre, info["hojas"])
                }

            df = orquestador.ejecutar(seleccion)
            records = df.to_dict("records")
            records = [{**r, "__row_id": i} for i, r in enumerate(records)]
            meta = {"archivos": list(seleccion.keys())}

            return records, records, meta, False, "Completado"

        except Exception as e:
            import traceback
            traceback.print_exc()
            return (dash.no_update, dash.no_update, dash.no_update,
                    dash.no_update, f"Error: {str(e)}")
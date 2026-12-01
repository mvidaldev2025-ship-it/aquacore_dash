# components/crud_costo_ap.py
from datetime import date
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def crud_costo_ap_layout(prefijo=""):
    return html.Div([

        # Header + botón nuevo
        html.Div([
            html.Div([
                html.P("El registro más reciente por empresa y sector es el vigente para los cálculos.",
                       style={"fontSize": "11px", "color": "var(--color-text-tertiary)",
                              "margin": "0"})
            ]),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                       id=f"{prefijo}cap-btn-nuevo",
                       color="success", n_clicks=0)
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between", "marginBottom": "1rem"}),

        # Tabla
        html.Div(id=f"{prefijo}cap-tabla-container"),

        # Modal agregar/editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}cap-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Empresa", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}cap-input-empresa",
                                  placeholder="Ej: HENG XIN CIA LTDA", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Sector", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}cap-input-sector",
                                  placeholder="Ej: H03", type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Fecha", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}cap-input-fecha", type="date")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Costo AP", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}cap-input-costo-ap",
                                  placeholder="Ej: 25.0", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Notas", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}cap-input-notas",
                                  placeholder="Opcional", type="text")
                    ], width=12, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}cap-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar", id=f"{prefijo}cap-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}cap-modal", is_open=False),

        # Modal confirmar borrar
        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar este registro?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}cap-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}cap-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}cap-modal-borrar", is_open=False),

        # Feedback
        dbc.Alert(id=f"{prefijo}cap-feedback",
                  is_open=False, duration=4000,
                  style={"marginTop": "8px", "fontSize": "13px"}),

        # Stores
        dcc.Store(id=f"{prefijo}cap-store-data"),
        dcc.Store(id=f"{prefijo}cap-store-id-seleccionado"),
        dcc.Store(id=f"{prefijo}cap-store-modo"),
    ])


def crud_costo_ap_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Cargar tabla
    @app.callback(
        Output(f"{prefijo}cap-tabla-container", "children"),
        Output(f"{prefijo}cap-store-data", "data"),
        Input(f"{prefijo}cap-store-modo", "data"),
        prevent_initial_call=False
    )
    def cargar_tabla(modo):
        records = orquestador.obtener_tabla() if orquestador else []
        if not records:
            return html.P("No hay registros de Costo AP.",
                          className="text-muted mt-3"), []

        th_style = {"padding": "9px 10px", "backgroundColor": "#1a1a2e",
                    "color": "white", "fontWeight": "500", "fontSize": "11px"}
        td_style = {"padding": "8px 10px", "fontSize": "12px",
                    "borderBottom": "0.5px solid var(--color-border-tertiary)"}

        vigentes = {}
        for r in records:
            key = f"{r.get('empresa')}_{r.get('sector')}"
            if key not in vigentes:
                vigentes[key] = r.get("id")

        filas = []
        for r in records:
            key = f"{r.get('empresa')}_{r.get('sector')}"
            es_vigente = vigentes.get(key) == r.get("id")
            filas.append(html.Tr([
                html.Td([
                    r.get("empresa", ""),
                    dbc.Badge("vigente", color="success",
                              className="ms-2", style={"fontSize": "10px"})
                    if es_vigente else ""
                ], style=td_style),
                html.Td(r.get("sector", ""), style={
                    **td_style,
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td(str(r.get("fecha", ""))[:10], style={
                    **td_style, "textAlign": "center",
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td(r.get("costo_ap", ""), style={
                    **td_style, "textAlign": "right",
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td(r.get("notas", ""), style={
                    **td_style,
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                html.Td([
                    dbc.Button("Editar",
                               id={"type": f"{prefijo}cap-btn-editar", "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px", "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar",
                               id={"type": f"{prefijo}cap-btn-borrar", "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px", "color": "var(--color-text-danger)"})
                ], style={**td_style, "textAlign": "center"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Empresa", style=th_style),
                    html.Th("Sector", style=th_style),
                    html.Th("Fecha", style={**th_style, "textAlign": "center"}),
                    html.Th("Costo AP", style={**th_style, "textAlign": "right"}),
                    html.Th("Notas", style=th_style),
                    html.Th("Acciones", style={**th_style, "textAlign": "center"}),
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflowX": "auto"}
        )
        return tabla, records

    # CALLBACK 2 — Controlar modal nuevo/editar
    @app.callback(
        Output(f"{prefijo}cap-modal", "is_open"),
        Output(f"{prefijo}cap-modal-titulo", "children"),
        Output(f"{prefijo}cap-input-empresa", "value"),
        Output(f"{prefijo}cap-input-sector", "value"),
        Output(f"{prefijo}cap-input-fecha", "value"),
        Output(f"{prefijo}cap-input-costo-ap", "value"),
        Output(f"{prefijo}cap-input-notas", "value"),
        Output(f"{prefijo}cap-store-id-seleccionado", "data"),
        Input(f"{prefijo}cap-btn-nuevo", "n_clicks"),
        Input(f"{prefijo}cap-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}cap-btn-guardar", "n_clicks"),
        Input({"type": f"{prefijo}cap-btn-editar", "index": dash.ALL}, "n_clicks"),
        State(f"{prefijo}cap-store-data", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar, store_data):
        triggered = callback_context.triggered_id
        cerrado = (False, dash.no_update, dash.no_update, dash.no_update,
                   dash.no_update, dash.no_update, dash.no_update, dash.no_update)

        if triggered == f"{prefijo}cap-btn-nuevo":
            return True, "Nuevo Costo AP", "", "", None, None, "", None

        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}cap-btn-editar":
            if not any(n_editar):
                return cerrado
            id_sel = triggered["index"]
            r = next((x for x in (store_data or []) if x.get("id") == id_sel), None)
            if not r:
                return cerrado
            return (True, "Editar Costo AP",
                    r.get("empresa", ""),
                    r.get("sector", ""),
                    str(r.get("fecha", ""))[:10],
                    r.get("costo_ap"),
                    r.get("notas", ""),
                    id_sel)

        return cerrado

    # CALLBACK 3 — Guardar
    @app.callback(
        Output(f"{prefijo}cap-feedback", "children"),
        Output(f"{prefijo}cap-feedback", "is_open"),
        Output(f"{prefijo}cap-feedback", "color"),
        Output(f"{prefijo}cap-store-modo", "data"),
        Input(f"{prefijo}cap-btn-guardar", "n_clicks"),
        State(f"{prefijo}cap-input-empresa", "value"),
        State(f"{prefijo}cap-input-sector", "value"),
        State(f"{prefijo}cap-input-fecha", "value"),
        State(f"{prefijo}cap-input-costo-ap", "value"),
        State(f"{prefijo}cap-input-notas", "value"),
        State(f"{prefijo}cap-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, empresa, sector, fecha, costo_ap, notas, id_sel):
        if not n:
            return dash.no_update, False, dash.no_update, dash.no_update
        if any(v is None or v == "" for v in [empresa, sector, fecha, costo_ap]):
            return "Complete empresa, sector, fecha y costo AP.", True, "danger", dash.no_update
        try:
            datos = {
                "empresa": empresa,
                "sector": sector,
                "fecha": date.fromisoformat(fecha),
                "costo_ap": float(costo_ap),
                "notas": notas or ""
            }
            ok, msg = orquestador.guardar(datos, id_sel)
            color = "success" if ok else "danger"
            return msg, True, color, {"refresh": True} if ok else dash.no_update
        except Exception as e:
            return f"Error: {str(e)}", True, "danger", dash.no_update

    # CALLBACK 4 — Controlar modal borrar
    @app.callback(
        Output(f"{prefijo}cap-modal-borrar", "is_open"),
        Output(f"{prefijo}cap-store-id-seleccionado", "data", allow_duplicate=True),
        Output(f"{prefijo}cap-store-modo", "data", allow_duplicate=True),
        Input({"type": f"{prefijo}cap-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}cap-btn-cancelar-borrar", "n_clicks"),
        Input(f"{prefijo}cap-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}cap-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, id_sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}cap-btn-borrar":
            if not any(n_borrar):
                return dash.no_update, dash.no_update, dash.no_update
            return True, triggered["index"], dash.no_update
        if triggered == f"{prefijo}cap-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}cap-btn-confirmar-borrar":
            if id_sel:
                orquestador.borrar(id_sel)
            return False, None, {"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update
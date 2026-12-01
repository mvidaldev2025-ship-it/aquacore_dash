# components/crud_estandares_curva.py
from datetime import date
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def crud_estandares_curva_layout(prefijo=""):
    return html.Div([

        # Header + botón nuevo
        html.Div([
            html.Div([
                html.P("El registro más reciente por empresa y sector es el vigente para los cálculos.",
                       style={"fontSize": "11px", "color": "var(--color-text-tertiary)",
                              "margin": "0"})
            ]),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                       id=f"{prefijo}ec-btn-nuevo",
                       color="success", n_clicks=0)
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between", "marginBottom": "1rem"}),

        # Tabla
        html.Div(id=f"{prefijo}ec-tabla-container"),

        # Modal agregar/editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}ec-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Empresa", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-empresa",
                                  placeholder="Ej: HENG XIN CIA LTDA", type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Sector", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-sector",
                                  placeholder="Ej: H03", type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Fecha", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-fecha", type="date")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Peso inicial (gr)", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-peso-inicial",
                                  placeholder="Ej: 0.5", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Gr/día", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-gr-dia",
                                  placeholder="Ej: 0.29", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("FCA", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-fca",
                                  placeholder="Ej: 1.3", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Larvas pre m²", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-larvas-pre",
                                  placeholder="Ej: 14.0", type="number", step=0.1)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Sob pre %", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-sob-pre",
                                  placeholder="Ej: 0.65", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Larvas engorde m²", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-larvas-engorde",
                                  placeholder="Ej: 11.6", type="number", step=0.1)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Sob engorde %", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-sob-engorde",
                                  placeholder="Ej: 0.75", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Mortalidad día", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-mortalidad",
                                  placeholder="Ej: 0.003246753", type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Costo larva/millar", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-costo-larva",
                                  placeholder="Ej: 2.3", type="number", step=0.01)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Notas", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}ec-input-notas",
                                  placeholder="Opcional", type="text")
                    ], width=12, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}ec-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar", id=f"{prefijo}ec-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}ec-modal", is_open=False, size="lg"),

        # Modal confirmar borrar
        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar este estándar?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}ec-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}ec-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}ec-modal-borrar", is_open=False),

        # Feedback
        dbc.Alert(id=f"{prefijo}ec-feedback",
                  is_open=False, duration=4000,
                  style={"marginTop": "8px", "fontSize": "13px"}),

        # Stores
        dcc.Store(id=f"{prefijo}ec-store-data"),
        dcc.Store(id=f"{prefijo}ec-store-id-seleccionado"),
        dcc.Store(id=f"{prefijo}ec-store-modo"),
    ])


def crud_estandares_curva_callbacks(app, prefijo="", orquestador=None):

    # CALLBACK 1 — Cargar tabla
    @app.callback(
        Output(f"{prefijo}ec-tabla-container", "children"),
        Output(f"{prefijo}ec-store-data", "data"),
        Input(f"{prefijo}ec-store-modo", "data"),
        prevent_initial_call=False
    )
    def cargar_tabla(modo):
        records = orquestador.obtener_tabla() if orquestador else []
        if not records:
            return html.P("No hay estándares de curva registrados.",
                          className="text-muted mt-3"), []

        th_style = {"padding": "9px 10px", "backgroundColor": "#1a1a2e",
                    "color": "white", "fontWeight": "500", "fontSize": "11px"}
        td_style = {"padding": "8px 10px", "fontSize": "12px",
                    "borderBottom": "0.5px solid var(--color-border-tertiary)"}

        # Vigente por empresa+sector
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
                    r.get("empresa", "") or "—",
                    dbc.Badge("vigente", color="success",
                              className="ms-2", style={"fontSize": "10px"})
                    if es_vigente else ""
                ], style=td_style),
                html.Td(r.get("sector", "") or "—", style=td_style),
                html.Td(str(r.get("fecha", ""))[:10], style={
                    **td_style,
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }),
                *[html.Td(r.get(c, ""), style={
                    **td_style,
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit"
                }) for c in ["peso_inicial_gr", "gr_dia", "fca", "larvas_pre_m2",
                              "sob_pre", "larvas_engorde_m2", "sob_engorde",
                              "mortalidad_dia", "costo_larva_millar"]],
                html.Td([
                    dbc.Button("Editar",
                               id={"type": f"{prefijo}ec-btn-editar", "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px", "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar",
                               id={"type": f"{prefijo}ec-btn-borrar", "index": r.get("id")},
                               size="sm", color="link",
                               style={"fontSize": "12px", "color": "var(--color-text-danger)"})
                ], style={**td_style, "textAlign": "center"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Empresa", style=th_style),
                    html.Th("Sector", style=th_style),
                    html.Th("Fecha", style=th_style),
                    *[html.Th(h, style=th_style) for h in [
                        "Peso ini.", "Gr/día", "FCA", "Larv. pre",
                        "Sob pre", "Larv. eng.", "Sob eng.",
                        "Mort. día", "Costo larva"]],
                    html.Th("Acciones", style={**th_style, "textAlign": "center"})
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflowX": "auto"}
        )
        return tabla, records

    # CALLBACK 2 — Controlar modal nuevo/editar
    @app.callback(
        Output(f"{prefijo}ec-modal", "is_open"),
        Output(f"{prefijo}ec-modal-titulo", "children"),
        Output(f"{prefijo}ec-input-empresa", "value"),
        Output(f"{prefijo}ec-input-sector", "value"),
        Output(f"{prefijo}ec-input-fecha", "value"),
        Output(f"{prefijo}ec-input-peso-inicial", "value"),
        Output(f"{prefijo}ec-input-gr-dia", "value"),
        Output(f"{prefijo}ec-input-fca", "value"),
        Output(f"{prefijo}ec-input-larvas-pre", "value"),
        Output(f"{prefijo}ec-input-sob-pre", "value"),
        Output(f"{prefijo}ec-input-larvas-engorde", "value"),
        Output(f"{prefijo}ec-input-sob-engorde", "value"),
        Output(f"{prefijo}ec-input-mortalidad", "value"),
        Output(f"{prefijo}ec-input-costo-larva", "value"),
        Output(f"{prefijo}ec-input-notas", "value"),
        Output(f"{prefijo}ec-store-id-seleccionado", "data"),
        Input(f"{prefijo}ec-btn-nuevo", "n_clicks"),
        Input(f"{prefijo}ec-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}ec-btn-guardar", "n_clicks"),
        Input({"type": f"{prefijo}ec-btn-editar", "index": dash.ALL}, "n_clicks"),
        State(f"{prefijo}ec-store-data", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar, store_data):
        triggered = callback_context.triggered_id
        cerrado = tuple([False] + [dash.no_update] * 15)

        if triggered == f"{prefijo}ec-btn-nuevo":
            return (True, "Nuevo estándar curva",
                    "", "", None, None, None, None, None,
                    None, None, None, "", None, "", None)

        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}ec-btn-editar":
            if not any(n_editar):
                return cerrado
            id_sel = triggered["index"]
            r = next((x for x in (store_data or []) if x.get("id") == id_sel), None)
            if not r:
                return cerrado
            return (True, "Editar estándar curva",
                    r.get("empresa", ""),
                    r.get("sector", ""),
                    str(r.get("fecha", ""))[:10],
                    r.get("peso_inicial_gr"), r.get("gr_dia"), r.get("fca"),
                    r.get("larvas_pre_m2"), r.get("sob_pre"),
                    r.get("larvas_engorde_m2"), r.get("sob_engorde"),
                    str(r.get("mortalidad_dia", "")),
                    r.get("costo_larva_millar"),
                    r.get("notas", ""), id_sel)

        return cerrado

    # CALLBACK 3 — Guardar
    @app.callback(
        Output(f"{prefijo}ec-feedback", "children"),
        Output(f"{prefijo}ec-feedback", "is_open"),
        Output(f"{prefijo}ec-feedback", "color"),
        Output(f"{prefijo}ec-store-modo", "data"),
        Input(f"{prefijo}ec-btn-guardar", "n_clicks"),
        State(f"{prefijo}ec-input-empresa", "value"),
        State(f"{prefijo}ec-input-sector", "value"),
        State(f"{prefijo}ec-input-fecha", "value"),
        State(f"{prefijo}ec-input-peso-inicial", "value"),
        State(f"{prefijo}ec-input-gr-dia", "value"),
        State(f"{prefijo}ec-input-fca", "value"),
        State(f"{prefijo}ec-input-larvas-pre", "value"),
        State(f"{prefijo}ec-input-sob-pre", "value"),
        State(f"{prefijo}ec-input-larvas-engorde", "value"),
        State(f"{prefijo}ec-input-sob-engorde", "value"),
        State(f"{prefijo}ec-input-mortalidad", "value"),
        State(f"{prefijo}ec-input-costo-larva", "value"),
        State(f"{prefijo}ec-input-notas", "value"),
        State(f"{prefijo}ec-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, empresa, sector, fecha, peso_ini, gr_dia, fca,
                larvas_pre, sob_pre, larvas_eng, sob_eng,
                mortalidad, costo_larva, notas, id_sel):
        if not n:
            return dash.no_update, False, dash.no_update, dash.no_update

        campos = [empresa, sector, fecha, peso_ini, gr_dia, fca,
                  larvas_pre, sob_pre, larvas_eng, sob_eng,
                  mortalidad, costo_larva]
        if any(v is None or v == "" for v in campos):
            return "Complete todos los campos obligatorios.", True, "danger", dash.no_update

        try:
            datos = {
                "empresa": empresa,
                "sector": sector,
                "fecha": date.fromisoformat(fecha),
                "peso_inicial_gr": float(peso_ini),
                "gr_dia": float(gr_dia),
                "fca": float(fca),
                "larvas_pre_m2": float(larvas_pre),
                "sob_pre": float(sob_pre),
                "larvas_engorde_m2": float(larvas_eng),
                "sob_engorde": float(sob_eng),
                "mortalidad_dia": float(mortalidad),
                "costo_larva_millar": float(costo_larva),
                "notas": notas or ""
            }
            ok, msg = orquestador.guardar(datos, id_sel)
            color = "success" if ok else "danger"
            return msg, True, color, {"refresh": True} if ok else dash.no_update
        except Exception as e:
            return f"Error: {str(e)}", True, "danger", dash.no_update

    # CALLBACK 4 — Controlar modal borrar
    @app.callback(
        Output(f"{prefijo}ec-modal-borrar", "is_open"),
        Output(f"{prefijo}ec-store-id-seleccionado", "data", allow_duplicate=True),
        Output(f"{prefijo}ec-store-modo", "data", allow_duplicate=True),
        Input({"type": f"{prefijo}ec-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}ec-btn-cancelar-borrar", "n_clicks"),
        Input(f"{prefijo}ec-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}ec-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, id_sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}ec-btn-borrar":
            if not any(n_borrar):
                return dash.no_update, dash.no_update, dash.no_update
            return True, triggered["index"], dash.no_update
        if triggered == f"{prefijo}ec-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}ec-btn-confirmar-borrar":
            if id_sel:
                orquestador.borrar(id_sel)
            return False, None, {"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update
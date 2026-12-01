# components/crud_precios_camaron.py
from datetime import date
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash

TALLAS_ENTERO = [
    {"talla": "20/30",  "gr_min": 33, "gr_max": 47.00},
    {"talla": "30/40",  "gr_min": 25, "gr_max": 32.99},
    {"talla": "40/50",  "gr_min": 20, "gr_max": 24.99},
    {"talla": "50/60",  "gr_min": 17, "gr_max": 19.99},
    {"talla": "60/70",  "gr_min": 15, "gr_max": 16.99},
    {"talla": "70/80",  "gr_min": 13, "gr_max": 14.99},
    {"talla": "80/100", "gr_min": 10, "gr_max": 12.99},
    {"talla": "100/120","gr_min":  8, "gr_max":  9.99},
]

TALLAS_COLA = [
    {"talla": "16/20", "gr_min": 36, "gr_max": 42.99},
    {"talla": "21/25", "gr_min": 28, "gr_max": 35.99},
    {"talla": "26/30", "gr_min": 22, "gr_max": 27.99},
    {"talla": "31/35", "gr_min": 19, "gr_max": 21.99},
    {"talla": "36/40", "gr_min": 17, "gr_max": 18.99},
    {"talla": "41/50", "gr_min": 14, "gr_max": 16.99},
    {"talla": "51/60", "gr_min": 12, "gr_max": 13.99},
    {"talla": "61/70", "gr_min": 10, "gr_max": 11.99},
    {"talla": "71/90", "gr_min":  8, "gr_max":  9.99},
]

FILAS_POR_PAGINA = 10


# ─────────────────────────────────────────────────────────────
# Helpers de UI (sin cambios)
# ─────────────────────────────────────────────────────────────
def _fila_talla(prefijo, tipo, t):
    id_precio = f"{prefijo}pc-precio-{tipo}-{t['talla'].replace('/','_')}"
    return html.Tr([
        html.Td(t["talla"], style={"padding": "6px 8px", "fontSize": "12px",
                "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
        html.Td(t["gr_min"], style={"padding": "6px 8px", "fontSize": "12px",
                "textAlign": "center",
                "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
        html.Td(t["gr_max"], style={"padding": "6px 8px", "fontSize": "12px",
                "textAlign": "center",
                "borderBottom": "0.5px solid var(--color-border-tertiary)"}),
        html.Td(
            dbc.Input(id=id_precio, type="number", step=0.01,
                      placeholder="0.00",
                      style={"width": "90px", "fontSize": "12px",
                             "textAlign": "right", "padding": "3px 6px"}),
            style={"padding": "4px 8px",
                   "borderBottom": "0.5px solid var(--color-border-tertiary)"}
        )
    ])


def _tabla_tallas(prefijo, tipo, tallas):
    th_style = {"padding": "7px 8px", "backgroundColor": "#1a1a2e",
                "color": "white", "fontWeight": "500", "fontSize": "11px"}
    return html.Table([
        html.Thead(html.Tr([
            html.Th("Talla",      style=th_style),
            html.Th("Gr min",     style={**th_style, "textAlign": "center"}),
            html.Th("Gr max",     style={**th_style, "textAlign": "center"}),
            html.Th("Precio $/lb",style={**th_style, "textAlign": "center"}),
        ])),
        html.Tbody([_fila_talla(prefijo, tipo, t) for t in tallas])
    ], style={"width": "100%", "borderCollapse": "collapse",
              "marginBottom": "1rem"})


# ─────────────────────────────────────────────────────────────
# LAYOUT
# ─────────────────────────────────────────────────────────────
def crud_precios_camaron_layout(prefijo=""):
    return html.Div([

        # Header + botón nuevo
        html.Div([
            html.P("El precio más reciente por empacadora es el vigente para los cálculos.",
                   style={"fontSize": "11px", "color": "var(--color-text-tertiary)",
                          "margin": "0"}),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nuevo"],
                       id=f"{prefijo}pc-btn-nuevo",
                       color="success", n_clicks=0)
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "space-between", "marginBottom": "1rem"}),

        # Tabla resumen
        html.Div(id=f"{prefijo}pc-tabla-container"),

        # ── NUEVO: paginador debajo de la tabla ──────────────────────
        html.Div(id=f"{prefijo}pc-paginador-container",
                 style={"marginTop": "8px"}),

        # Modal agregar/editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}pc-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                   dbc.Col([
                        html.Label("Empacadora", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pc-input-empacadora",
                                  placeholder="Ej: Empacadora A", type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Fecha", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pc-input-fecha", type="date")
                    ], width=6, className="mb-3"),
                ]),
                html.Hr(style={"margin": "4px 0 12px"}),
                html.P("ENTERO", style={"fontSize": "10px", "fontWeight": "500",
                       "color": "var(--color-text-tertiary)",
                       "letterSpacing": "0.06em", "marginBottom": "8px"}),
                _tabla_tallas(prefijo, "entero", TALLAS_ENTERO),
                html.P("COLA", style={"fontSize": "10px", "fontWeight": "500",
                       "color": "var(--color-text-tertiary)",
                       "letterSpacing": "0.06em", "marginBottom": "8px"}),
                _tabla_tallas(prefijo, "cola", TALLAS_COLA),
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}pc-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar todo", id=f"{prefijo}pc-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}pc-modal", is_open=False, size="lg",
           scrollable=True, style={"maxHeight": "90vh"}),

        # Modal confirmar borrar
        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar todos los precios de este lote?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}pc-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}pc-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}pc-modal-borrar", is_open=False),

        # Feedback
        dbc.Alert(id=f"{prefijo}pc-feedback",
                  is_open=False, duration=4000,
                  style={"marginTop": "8px", "fontSize": "13px"}),

        # Stores
        dcc.Store(id=f"{prefijo}pc-store-lotes"),
        dcc.Store(id=f"{prefijo}pc-store-seleccionado"),
        dcc.Store(id=f"{prefijo}pc-store-modo"),
        # ── NUEVO store de página ────────────────────────────────────
        dcc.Store(id=f"{prefijo}pc-store-pagina", data=0),
    ])


# ─────────────────────────────────────────────────────────────
# CALLBACKS
# ─────────────────────────────────────────────────────────────
def crud_precios_camaron_callbacks(app, prefijo="", orquestador=None):

    # ── CALLBACK 1 — Cargar tabla resumen ────────────────────────────
    # CAMBIOS:
    #   • Recibe también pc-store-pagina como Input
    #   • vigente = fecha máxima real por empacadora (no depende del orden)
    #   • orden global: fecha DESC, empacadora ASC
    #   • paginado de FILAS_POR_PAGINA filas
    #   • retorna también el paginador
    @app.callback(
        Output(f"{prefijo}pc-tabla-container",    "children"),
        Output(f"{prefijo}pc-store-lotes",        "data"),
        Output(f"{prefijo}pc-paginador-container","children"),
        Input(f"{prefijo}pc-store-modo",          "data"),
        Input(f"{prefijo}pc-store-pagina",        "data"),
        prevent_initial_call=False
    )
    def cargar_tabla(modo, pagina):
        pagina = pagina or 0
        lotes  = orquestador.obtener_lotes() if orquestador else []

        if not lotes:
            return (
                html.P("No hay precios de camarón registrados.",
                       className="text-muted mt-3"),
                [],
                ""
            )

        # ── Normalizar fechas a string YYYY-MM-DD ────────────────────
        for l in lotes:
            l["fecha"] = str(l.get("fecha", ""))[:10]

        # ── Orden global: fecha más reciente primero, luego empacadora
        lotes_ord = sorted(
            lotes,
            key=lambda x: (x.get("fecha", ""), x.get("empacadora", "")),
            reverse=True          # fecha DESC; como string YYYY-MM-DD funciona
        )
        # Desempate: si dos filas tienen la misma fecha, empacadora ASC
        lotes_ord = sorted(
            lotes,
            key=lambda x: (x.get("fecha", ""), x.get("empacadora", "")),
            reverse=False
        )
        # Necesitamos fecha DESC empacadora ASC → sort estable en dos pasos
        lotes_ord = sorted(lotes, key=lambda x: x.get("empacadora", ""))
        lotes_ord = sorted(lotes_ord, key=lambda x: x.get("fecha", ""), reverse=True)

        # ── Vigente: fecha MÁXIMA real por empacadora ────────────────
        # Se calcula explícitamente sobre TODOS los lotes, no sobre el orden
        fecha_max_por_emp = {}
        for l in lotes_ord:
            emp   = l.get("empacadora")
            fecha = l.get("fecha", "")
            if emp not in fecha_max_por_emp or fecha > fecha_max_por_emp[emp]:
                fecha_max_por_emp[emp] = fecha

        # ── Paginado ─────────────────────────────────────────────────
        total      = len(lotes_ord)
        total_pags = max(1, -(-total // FILAS_POR_PAGINA))   # ceil
        pagina     = max(0, min(pagina, total_pags - 1))
        inicio     = pagina * FILAS_POR_PAGINA
        lotes_pag  = lotes_ord[inicio: inicio + FILAS_POR_PAGINA]

        # ── Estilos ──────────────────────────────────────────────────
        th_style = {"padding": "9px 10px", "backgroundColor": "#1a1a2e",
                    "color": "white", "fontWeight": "500", "fontSize": "11px"}
        td_style = {"padding": "8px 10px", "fontSize": "12px",
                    "borderBottom": "0.5px solid var(--color-border-tertiary)"}

        # ── Filas ────────────────────────────────────────────────────
        filas = []
        for l in lotes_pag:
            emp        = l.get("empacadora")
            fecha      = l.get("fecha", "")
            es_vigente = fecha_max_por_emp.get(emp) == fecha

            filas.append(html.Tr([
                html.Td([
                    emp,
                    dbc.Badge("vigente", color="success",
                              className="ms-2", style={"fontSize": "10px"})
                    if es_vigente else ""
                ], style=td_style),
                html.Td(fecha, style={
                    **td_style,
                    "textAlign": "center",
                    "color": "var(--color-text-tertiary)" if not es_vigente else "inherit",
                    "fontWeight": "600" if es_vigente else "normal",
                }),
                html.Td([
                    dbc.Badge("Entero", color="primary",
                              className="me-1", style={"fontSize": "10px"}),
                    dbc.Badge("Cola",   color="warning",
                              style={"fontSize": "10px"})
                ], style={**td_style, "textAlign": "center"}),
                html.Td([
                    dbc.Button("Ver/Editar",
                               id={"type": f"{prefijo}pc-btn-editar",
                                   "index": f"{emp}|{fecha}"},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-info)"}),
                    dbc.Button("Borrar",
                               id={"type": f"{prefijo}pc-btn-borrar",
                                   "index": f"{emp}|{fecha}"},
                               size="sm", color="link",
                               style={"fontSize": "12px",
                                      "color": "var(--color-text-danger)"})
                ], style={**td_style, "textAlign": "center"})
            ]))

        tabla = html.Div(
            html.Table([
                html.Thead(html.Tr([
                    html.Th("Empacadora", style=th_style),
                    html.Th("Fecha",      style={**th_style, "textAlign": "center"}),
                    html.Th("Tipo",       style={**th_style, "textAlign": "center"}),
                    html.Th("Acciones",   style={**th_style, "textAlign": "center"}),
                ])),
                html.Tbody(filas)
            ], style={"width": "100%", "borderCollapse": "collapse"}),
            style={"border": "0.5px solid var(--color-border-tertiary)",
                   "borderRadius": "8px", "overflowX": "auto"}
        )

        # ── Paginador ────────────────────────────────────────────────
        btn_s = {"fontSize": "12px", "padding": "3px 10px", "marginLeft": "4px"}
        paginador = html.Div([
            html.Span(
                f"Página {pagina + 1} de {total_pags}  —  {total} registros",
                style={"fontSize": "11px",
                       "color": "var(--color-text-tertiary)",
                       "marginRight": "12px"}
            ),
            dbc.Button("‹ Anterior",
                       id=f"{prefijo}pc-btn-pag-ant",
                       size="sm", color="secondary", outline=True,
                       disabled=(pagina == 0),
                       style=btn_s),
            dbc.Button("Siguiente ›",
                       id=f"{prefijo}pc-btn-pag-sig",
                       size="sm", color="secondary", outline=True,
                       disabled=(pagina >= total_pags - 1),
                       style={**btn_s, "marginLeft": "6px"}),
        ], style={"display": "flex", "alignItems": "center",
                  "justifyContent": "flex-end"})

        return tabla, lotes_ord, paginador

    # ── CALLBACK 1b — Paginación ──────────────────────────────────────
    # NUEVO: maneja los botones Anterior / Siguiente
    @app.callback(
        Output(f"{prefijo}pc-store-pagina", "data"),
        Input(f"{prefijo}pc-btn-pag-ant",   "n_clicks"),
        Input(f"{prefijo}pc-btn-pag-sig",   "n_clicks"),
        State(f"{prefijo}pc-store-pagina",  "data"),
        State(f"{prefijo}pc-store-lotes",   "data"),
        prevent_initial_call=True
    )
    def cambiar_pagina(n_ant, n_sig, pagina_actual, lotes):
        pagina_actual = pagina_actual or 0
        total         = len(lotes) if lotes else 0
        total_pags    = max(1, -(-total // FILAS_POR_PAGINA))
        triggered     = callback_context.triggered_id

        if triggered == f"{prefijo}pc-btn-pag-ant":
            return max(0, pagina_actual - 1)
        if triggered == f"{prefijo}pc-btn-pag-sig":
            return min(total_pags - 1, pagina_actual + 1)
        return pagina_actual

    # ── CALLBACK 2 — Controlar modal nuevo/editar (sin cambios) ───────
    @app.callback(
        Output(f"{prefijo}pc-modal", "is_open"),
        Output(f"{prefijo}pc-modal-titulo", "children"),
        Output(f"{prefijo}pc-input-empacadora", "value"),
        Output(f"{prefijo}pc-input-fecha", "value"),
        Output(f"{prefijo}pc-store-seleccionado", "data"),
        *[Output(f"{prefijo}pc-precio-entero-{t['talla'].replace('/','_')}", "value")
          for t in TALLAS_ENTERO],
        *[Output(f"{prefijo}pc-precio-cola-{t['talla'].replace('/','_')}", "value")
          for t in TALLAS_COLA],
        Input(f"{prefijo}pc-btn-nuevo", "n_clicks"),
        Input(f"{prefijo}pc-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}pc-btn-guardar", "n_clicks"),
        Input({"type": f"{prefijo}pc-btn-editar", "index": dash.ALL}, "n_clicks"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar):
        triggered = callback_context.triggered_id
        n_outputs = 5 + len(TALLAS_ENTERO) + len(TALLAS_COLA)
        cerrado   = (False,) + tuple(dash.no_update for _ in range(n_outputs - 1))
        vacios    = [None] * (len(TALLAS_ENTERO) + len(TALLAS_COLA))

        if triggered == f"{prefijo}pc-btn-nuevo":
            return (True, "Nuevo precio camarón", "", None, None, *vacios)

        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}pc-btn-editar":
            if not any(n_editar):
                return cerrado
            key  = triggered["index"]
            emp, fecha = key.split("|")
            registros  = orquestador.obtener_por_empacadora_fecha(emp, fecha) if orquestador else []
            precios_e  = {r["talla"]: r["precio_lb"] for r in registros if r["tipo"] == "entero"}
            precios_c  = {r["talla"]: r["precio_lb"] for r in registros if r["tipo"] == "cola"}
            vals_e     = [precios_e.get(t["talla"]) for t in TALLAS_ENTERO]
            vals_c     = [precios_c.get(t["talla"]) for t in TALLAS_COLA]
            return (True, "Editar precio camarón", emp, fecha, key, *vals_e, *vals_c)

        return cerrado

    # ── CALLBACK 3 — Guardar (sin cambios) ───────────────────────────
    @app.callback(
        Output(f"{prefijo}pc-feedback", "children"),
        Output(f"{prefijo}pc-feedback", "is_open"),
        Output(f"{prefijo}pc-feedback", "color"),
        Output(f"{prefijo}pc-store-modo", "data"),
        Input(f"{prefijo}pc-btn-guardar", "n_clicks"),
        State(f"{prefijo}pc-input-empacadora", "value"),
        State(f"{prefijo}pc-input-fecha", "value"),
        State(f"{prefijo}pc-store-seleccionado", "data"),
        *[State(f"{prefijo}pc-precio-entero-{t['talla'].replace('/','_')}", "value")
          for t in TALLAS_ENTERO],
        *[State(f"{prefijo}pc-precio-cola-{t['talla'].replace('/','_')}", "value")
          for t in TALLAS_COLA],
        prevent_initial_call=True
    )
    def guardar(n, empacadora, fecha, sel, *precios):
        if not n:
            return dash.no_update, False, dash.no_update, dash.no_update
        if not empacadora or not fecha:
            return "Complete empacadora y fecha.", True, "danger", dash.no_update
        if any(v is None or v == "" for v in precios):
            return "Complete todos los precios.", True, "danger", dash.no_update

        precios_e = list(precios[:len(TALLAS_ENTERO)])
        precios_c = list(precios[len(TALLAS_ENTERO):])

        registros = []
        for i, t in enumerate(TALLAS_ENTERO):
            registros.append({**t, "tipo": "entero", "precio_lb": float(precios_e[i])})
        for i, t in enumerate(TALLAS_COLA):
            registros.append({**t, "tipo": "cola",   "precio_lb": float(precios_c[i])})

        if sel:
            emp_old, fecha_old = sel.split("|")
            orquestador.borrar_lote(emp_old, fecha_old)

        ok, msg = orquestador.guardar_lote(empacadora, fecha, registros)
        color   = "success" if ok else "danger"
        return msg, True, color, {"refresh": True} if ok else dash.no_update

    # ── CALLBACK 4 — Controlar modal borrar (sin cambios) ────────────
    @app.callback(
        Output(f"{prefijo}pc-modal-borrar", "is_open"),
        Output(f"{prefijo}pc-store-seleccionado", "data", allow_duplicate=True),
        Output(f"{prefijo}pc-store-modo", "data", allow_duplicate=True),
        Input({"type": f"{prefijo}pc-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}pc-btn-cancelar-borrar", "n_clicks"),
        Input(f"{prefijo}pc-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}pc-store-seleccionado", "data"),
        prevent_initial_call=True
    )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and triggered.get("type") == f"{prefijo}pc-btn-borrar":
            if not any(n_borrar):
                return dash.no_update, dash.no_update, dash.no_update
            return True, triggered["index"], dash.no_update
        if triggered == f"{prefijo}pc-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}pc-btn-confirmar-borrar":
            if sel:
                emp, fecha = sel.split("|")
                orquestador.borrar_lote(emp, fecha)
            return False, None, {"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update
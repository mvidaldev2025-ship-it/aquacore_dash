# components/parametros_proyeccion/pp_modal.py
from datetime import date
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash

DIST_CONFIG = {
    "normal":      ("Media (μ)",     "Desv. Est. (σ)", False, None),
    "lognormal":   ("Media log (μ)", "Desv. log (σ)",  False, None),
    "gamma":       ("Shape (a)",     "Scale (s)",      False, None),
    "beta":        ("Alpha (a)",     "Beta (b)",       True,  "Param. extra"),
    "exponencial": ("Scale (λ)",     None,             False, None),
}

OPCIONES_DIST  = [{"label": k.capitalize(), "value": k} for k in DIST_CONFIG]
OPCIONES_PARAM = [
    {"label": "Crecimiento diario (gr_dia)", "value": "gr_dia"},
    {"label": "Mortalidad (mortalidad)",     "value": "mortalidad"},
    {"label": "Costo AP (costo_ap)",         "value": "costo_ap"},
]


def pp_modal_layout(prefijo=""):
    return html.Div([

        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}pp-modal-titulo",
                                    children="Parámetro")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Empresa", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-empresa",
                                  placeholder="Ej: GOLDCAMARON C LTDA",
                                  type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Sector", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-sector",
                                  placeholder="Ej: H03",
                                  type="text")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Parámetro", style={"fontSize": "12px"}),
                        dbc.Select(id=f"{prefijo}pp-input-parametro",
                                   options=OPCIONES_PARAM,
                                   value=None)
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label("Distribución", style={"fontSize": "12px"}),
                        dbc.Select(id=f"{prefijo}pp-input-distribucion",
                                   options=OPCIONES_DIST,
                                   value="normal")
                    ], width=6, className="mb-3"),
                    dbc.Col([
                        html.Label(id=f"{prefijo}pp-label-mu",
                                   children="Media (μ)",
                                   style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-mu",
                                  type="number", step=0.00001,
                                  placeholder="0.0")
                    ], width=4, className="mb-3"),
                    dbc.Col([
                        html.Label(id=f"{prefijo}pp-label-sigma",
                                   children="Desv. Est. (σ)",
                                   style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-sigma",
                                  type="number", step=0.00001,
                                  placeholder="0.0")
                    ], id=f"{prefijo}pp-col-sigma",
                       width=4, className="mb-3"),
                    dbc.Col([
                        html.Label(id=f"{prefijo}pp-label-extra",
                                   children="Param. extra",
                                   style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-extra",
                                  type="number", step=0.00001,
                                  placeholder="0.0")
                    ], id=f"{prefijo}pp-col-extra",
                       width=4, className="mb-3",
                       style={"display": "none"}),
                    dbc.Col([
                        html.Label("Fecha", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-fecha",
                                  type="date",
                                  value=str(date.today()))
                    ], width=4, className="mb-3"),
                    dbc.Col([
                        html.Label("Notas", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}pp-input-notas",
                                  placeholder="Opcional", type="text")
                    ], width=8, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}pp-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button("Guardar",  id=f"{prefijo}pp-btn-guardar",
                           color="success")
            ])
        ], id=f"{prefijo}pp-modal", is_open=False, size="lg"),

        dbc.Modal([
            dbc.ModalHeader(html.H5("Confirmar eliminación")),
            dbc.ModalBody("¿Está seguro que desea eliminar este registro?"),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}pp-btn-cancelar-borrar",
                           color="secondary", className="me-2"),
                dbc.Button("Eliminar", id=f"{prefijo}pp-btn-confirmar-borrar",
                           color="danger")
            ])
        ], id=f"{prefijo}pp-modal-borrar", is_open=False),

    ])


def pp_modal_callbacks(app, prefijo="", orquestador=None):

    # CB1 — Labels dinámicos según distribución
    @app.callback(
        Output(f"{prefijo}pp-label-mu",    "children"),
        Output(f"{prefijo}pp-label-sigma", "children"),
        Output(f"{prefijo}pp-col-sigma",   "style"),
        Output(f"{prefijo}pp-col-extra",   "style"),
        Output(f"{prefijo}pp-label-extra", "children"),
        Input(f"{prefijo}pp-input-distribucion", "value"),
        prevent_initial_call=True
    )
    def actualizar_labels(dist):
        cfg = DIST_CONFIG.get(dist or "normal", DIST_CONFIG["normal"])
        label_mu, label_sigma, usa_extra, label_extra = cfg
        sigma_style = {"display": "none"} if label_sigma is None else {}
        extra_style = {} if usa_extra else {"display": "none"}
        return (label_mu, label_sigma or "", sigma_style,
                extra_style, label_extra or "Param. extra")

    # CB2 — Abrir/cerrar modal
    @app.callback(
        Output(f"{prefijo}pp-modal",                 "is_open"),
        Output(f"{prefijo}pp-modal-titulo",          "children"),
        Output(f"{prefijo}pp-input-empresa",         "value"),
        Output(f"{prefijo}pp-input-sector",          "value"),
        Output(f"{prefijo}pp-input-parametro",       "value"),
        Output(f"{prefijo}pp-input-distribucion",    "value"),
        Output(f"{prefijo}pp-input-mu",              "value"),
        Output(f"{prefijo}pp-input-sigma",           "value"),
        Output(f"{prefijo}pp-input-extra",           "value"),
        Output(f"{prefijo}pp-input-fecha",           "value"),
        Output(f"{prefijo}pp-input-notas",           "value"),
        Output(f"{prefijo}pp-store-id-seleccionado", "data"),
        Input(f"{prefijo}pp-btn-nuevo",    "n_clicks"),
        Input(f"{prefijo}pp-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}pp-btn-guardar",  "n_clicks"),
        Input({"type": f"{prefijo}pp-btn-editar", "index": dash.ALL}, "n_clicks"),
        State(f"{prefijo}pp-store-data",   "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_guardar, n_editar, store_data):
        triggered = callback_context.triggered_id
        cerrado   = (False, dash.no_update, dash.no_update, dash.no_update,
                     dash.no_update, dash.no_update, dash.no_update,
                     dash.no_update, dash.no_update, dash.no_update,
                     dash.no_update, dash.no_update)

        if triggered == f"{prefijo}pp-btn-nuevo":
            return (True, "Nuevo parámetro de proyección",
                    "", "", None, "normal",
                    None, None, None, str(date.today()), "", None)

        if isinstance(triggered, dict) and \
                triggered.get("type") == f"{prefijo}pp-btn-editar":
            if not any(n_editar):
                return cerrado
            id_sel = triggered["index"]
            r = next((x for x in (store_data or [])
                      if x.get("id") == id_sel), None)
            if not r:
                return cerrado
            return (True, "Editar parámetro de proyección",
                    r.get("empresa", ""),
                    r.get("sector",  ""),
                    r.get("parametro"),
                    r.get("distribucion", "normal"),
                    r.get("mu"),
                    r.get("sigma"),
                    r.get("param_extra"),
                    str(r.get("fecha", date.today()))[:10],
                    r.get("notas", ""),
                    id_sel)

        return cerrado

    # CB3 — Guardar
    @app.callback(
        Output(f"{prefijo}pp-feedback",   "children"),
        Output(f"{prefijo}pp-feedback",   "is_open"),
        Output(f"{prefijo}pp-feedback",   "color"),
        Output(f"{prefijo}pp-store-modo", "data"),
        Input(f"{prefijo}pp-btn-guardar", "n_clicks"),
        State(f"{prefijo}pp-input-empresa",         "value"),
        State(f"{prefijo}pp-input-sector",          "value"),
        State(f"{prefijo}pp-input-parametro",       "value"),
        State(f"{prefijo}pp-input-distribucion",    "value"),
        State(f"{prefijo}pp-input-mu",              "value"),
        State(f"{prefijo}pp-input-sigma",           "value"),
        State(f"{prefijo}pp-input-extra",           "value"),
        State(f"{prefijo}pp-input-fecha",           "value"),
        State(f"{prefijo}pp-input-notas",           "value"),
        State(f"{prefijo}pp-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, empresa, sector, parametro, distribucion,
                mu, sigma, param_extra, fecha, notas, id_sel):
        if not n:
            return dash.no_update, False, dash.no_update, dash.no_update
        if any(v is None or v == "" for v in [empresa, sector, parametro,
                                               distribucion, mu, fecha]):
            return "Complete todos los campos obligatorios.", True, "danger", dash.no_update
        try:
            datos = {
                "empresa":      empresa,
                "sector":       sector,
                "parametro":    parametro,
                "distribucion": distribucion,
                "mu":           float(mu),
                "sigma":        float(sigma) if sigma is not None else None,
                "param_extra":  float(param_extra) if param_extra is not None else None,
                "fecha":        fecha,
                "notas":        notas or "",
            }
            ok, msg = orquestador.guardar(datos, id_sel)
            color   = "success" if ok else "danger"
            return msg, True, color, {"refresh": True} if ok else dash.no_update
        except Exception as e:
            return f"Error: {str(e)}", True, "danger", dash.no_update

    # CB4 — Borrar
    @app.callback(
        Output(f"{prefijo}pp-modal-borrar",          "is_open"),
        Output(f"{prefijo}pp-store-id-seleccionado", "data",
               allow_duplicate=True),
        Output(f"{prefijo}pp-store-modo",            "data",
               allow_duplicate=True),
        Input({"type": f"{prefijo}pp-btn-borrar", "index": dash.ALL}, "n_clicks"),
        Input(f"{prefijo}pp-btn-cancelar-borrar",  "n_clicks"),
        Input(f"{prefijo}pp-btn-confirmar-borrar", "n_clicks"),
        State(f"{prefijo}pp-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def controlar_modal_borrar(n_borrar, n_cancelar, n_confirmar, id_sel):
        triggered = callback_context.triggered_id
        if isinstance(triggered, dict) and \
                triggered.get("type") == f"{prefijo}pp-btn-borrar":
            if not any(n_borrar):
                return dash.no_update, dash.no_update, dash.no_update
            return True, triggered["index"], dash.no_update
        if triggered == f"{prefijo}pp-btn-cancelar-borrar":
            return False, dash.no_update, dash.no_update
        if triggered == f"{prefijo}pp-btn-confirmar-borrar":
            if id_sel:
                orquestador.borrar(id_sel)
            return False, None, {"refresh": True}
        return dash.no_update, dash.no_update, dash.no_update
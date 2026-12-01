# crud_reglas_categoria.py — version final con campo categoria
from dash import html, dcc
import dash_bootstrap_components as dbc
import dash

from modules.compras_k.componentes.crud_reglas_categoria.boton_exportar_plantilla_rc.boton_exportar_plantilla_rc import boton_exportar_plantilla_rc_layout, boton_exportar_plantilla_rc_callbacks
from modules.compras_k.componentes.crud_reglas_categoria.boton_cargar_excel_rc.boton_cargar_excel_rc import boton_cargar_excel_rc_layout, boton_cargar_excel_rc_callbacks
from modules.compras_k.componentes.crud_reglas_categoria.boton_cargar_excel_rc.orquestador_carga_reglas_rc import OrquestadorCargaReglasRc
from modules.compras_k.componentes.crud_reglas_categoria.boton_guardar_bd_rc.boton_guardar_bd_rc import boton_guardar_bd_rc_layout, boton_guardar_bd_rc_individual_callbacks
from modules.compras_k.componentes.crud_reglas_categoria.boton_guardar_bd_rc.orquestador_reglas_categoria_rc import OrquestadorReglasCategoriaRc
from modules.compras_k.componentes.crud_reglas_categoria.tabla_reglas_categoria_rc.tabla_reglas_categoria_rc import tabla_reglas_categoria_rc_layout, tabla_reglas_categoria_rc_callbacks
from modules.compras_k.componentes.crud_reglas_categoria.boton_exportar_reglas_bd.boton_exportar_reglas_bd import boton_exportar_reglas_bd_layout


def crud_reglas_categoria_layout(prefijo=""):
    return html.Div([
        html.P("Asigna categoria de compras y reporte segun empresa, categoria, transaccion y producto",
               style={"fontSize": "11px", "color": "var(--color-text-tertiary)", "margin": "0 0 12px"}),

        html.Div([
            boton_exportar_plantilla_rc_layout(prefijo=prefijo),
            boton_cargar_excel_rc_layout(prefijo=prefijo),
            boton_exportar_reglas_bd_layout(prefijo=prefijo),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nueva regla"],
                       id=f"{prefijo}rc-btn-nuevo", color="success", size="sm", n_clicks=0),
        ], style={"display": "flex", "gap": "8px", "marginBottom": "14px"}),

        tabla_reglas_categoria_rc_layout(prefijo=prefijo),
        
        dcc.Store(id=f"{prefijo}rc-store-id-seleccionado"),

        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}rc-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Empresa", style={"fontSize": "12px"}),
                        dcc.Dropdown(id=f"{prefijo}rc-input-empresa", options=[], placeholder="Selecciona empresa")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Categoria", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rc-input-categoria", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Transaccion", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rc-input-transaccion", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Producto", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rc-input-producto", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Categoria compras", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rc-input-cat-compras", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Categoria reporte", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rc-input-cat-reporte", type="text")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Activo", style={"fontSize": "12px"}),
                        dcc.Dropdown(id=f"{prefijo}rc-input-activo",
                                     options=[{"label": "Si", "value": 1}, {"label": "No", "value": 0}],
                                     value=1, clearable=False)
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Tipo Empresa", style={"fontSize": "12px"}),
                        dcc.Dropdown(id=f"{prefijo}rc-input-tipo-empresa",
                                    options=[{"label": t, "value": t} for t in
                                             ["CAMARONERA", "LABORATORIO", "TRANSPORTE", "OTRO"]],
                                    placeholder="Selecciona tipo")
                    ], width=12, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}rc-btn-cancelar", color="secondary", className="me-2"),
                boton_guardar_bd_rc_layout(prefijo=prefijo, id_sufijo="", label="Guardar"),
            ])
        ], id=f"{prefijo}rc-modal", is_open=False),
    ])


def crud_reglas_categoria_callbacks(app, prefijo=""):
    orquestador = OrquestadorReglasCategoriaRc()
    orquestador_carga = OrquestadorCargaReglasRc()

    boton_exportar_plantilla_rc_callbacks(app, prefijo=prefijo)
    boton_cargar_excel_rc_callbacks(app, prefijo=prefijo, orquestador=orquestador_carga, orquestador_bd=orquestador)
    boton_guardar_bd_rc_individual_callbacks(app, prefijo=prefijo, orquestador=orquestador)

    tabla_reglas_categoria_rc_callbacks(
        app, prefijo=prefijo, orquestador=orquestador,
        refresh_inputs=[
            (f"{prefijo}bgbdrc-feedback", "children"),
            (f"{prefijo}rc-store-cargar-excel-ok", "data"),
            (f"{prefijo}rc-btn-nuevo", "n_clicks"),
        ]
    )

   # @app.callback(
       # dash.Output(f"{prefijo}rc-input-empresa", "options"),
       # dash.Input(f"{prefijo}rc-modal", "is_open"),
       # prevent_initial_call=True
   # )
   # def cargar_empresas(is_open):
     #   if not is_open:
     #       raise dash.exceptions.PreventUpdate
     ##   empresas = orquestador.obtener_empresas_unicas()
     #   return [{"label": e, "value": e} for e in empresas]

    @app.callback(
        dash.Output(f"{prefijo}rc-input-empresa", "options"),
        dash.Output(f"{prefijo}rc-modal", "is_open"),
        dash.Output(f"{prefijo}rc-modal-titulo", "children"),
        dash.Output(f"{prefijo}rc-input-empresa", "value"),
        dash.Output(f"{prefijo}rc-input-categoria", "value"),
        dash.Output(f"{prefijo}rc-input-transaccion", "value"),
        dash.Output(f"{prefijo}rc-input-producto", "value"),
        dash.Output(f"{prefijo}rc-input-cat-compras", "value"),
        dash.Output(f"{prefijo}rc-input-cat-reporte", "value"),
        dash.Output(f"{prefijo}rc-input-activo", "value"),
        dash.Output(f"{prefijo}rc-input-tipo-empresa", "value"),
        dash.Output(f"{prefijo}rc-input-empresa", "disabled"),
        dash.Output(f"{prefijo}rc-input-categoria", "disabled"),
        dash.Output(f"{prefijo}rc-input-transaccion", "disabled"),
        dash.Output(f"{prefijo}rc-input-producto", "disabled"),
        dash.Output(f"{prefijo}rc-store-id-seleccionado", "data", allow_duplicate=True),
        dash.Input(f"{prefijo}rc-btn-nuevo", "n_clicks"),
        dash.Input(f"{prefijo}rc-btn-cancelar", "n_clicks"),
        dash.Input(f"{prefijo}trc-btn-editar-sel", "n_clicks"),
        dash.State(f"{prefijo}trc-store-fila-seleccionada", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_editar, fila_sel):
        opciones = [{"label": e, "value": e} for e in orquestador.obtener_empresas_unicas()]
        triggered = dash.callback_context.triggered_id

        if triggered == f"{prefijo}rc-btn-nuevo":
            return opciones, True, "Nueva regla", None, "", "", "", "", "", 1, None, \
                False, False, False, False, None

        if triggered == f"{prefijo}rc-btn-cancelar":
            return (dash.no_update, False,) + (dash.no_update,) * 14

        if triggered == f"{prefijo}trc-btn-editar-sel":
            if not fila_sel:
                raise dash.exceptions.PreventUpdate
            r = fila_sel
            return opciones, True, "Editar regla", r["empresa"], r["categoria"], r["transaccion"], r["producto"], \
                r["categoria_compras"], r["categoria_reporte"], r["activo"], r.get("tipo_empresa", ""), \
                True, True, True, True, r["id"]

        raise dash.exceptions.PreventUpdate
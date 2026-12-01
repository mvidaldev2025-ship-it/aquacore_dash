# modules/compras_k/componentes/crud_reglas_sector/crud_reglas_sector.py
from dash import html, dcc
import dash_bootstrap_components as dbc
import dash

from modules.compras_k.componentes.crud_reglas_sector.boton_exportar_plantilla_rs.boton_exportar_plantilla_rs import boton_exportar_plantilla_rs_layout, boton_exportar_plantilla_rs_callbacks
from modules.compras_k.componentes.crud_reglas_sector.boton_cargar_excel_rs.boton_cargar_excel_rs import boton_cargar_excel_rs_layout, boton_cargar_excel_rs_callbacks
from modules.compras_k.componentes.crud_reglas_sector.boton_cargar_excel_rs.orquestador_carga_reglas_rs import OrquestadorCargaReglasRs
from modules.compras_k.componentes.crud_reglas_sector.boton_guardar_bd_rs.boton_guardar_bd_rs import boton_guardar_bd_rs_layout, boton_guardar_bd_rs_individual_callbacks
from modules.compras_k.componentes.crud_reglas_sector.boton_guardar_bd_rs.orquestador_reglas_sector_rs import OrquestadorReglasSectorRs
from modules.compras_k.componentes.crud_reglas_sector.boton_exportar_reglas_bd_rs.boton_exportar_reglas_bd_rs import boton_exportar_reglas_bd_rs_layout, boton_exportar_reglas_bd_rs_callbacks
from modules.compras_k.componentes.crud_reglas_sector.boton_exportar_reglas_bd_rs.orquestador_exportar_reglas_bd_rs import OrquestadorExportarReglasBdRs
from modules.compras_k.componentes.crud_reglas_sector.tabla_reglas_sector_rs.tabla_reglas_sector_rs import tabla_reglas_sector_rs_layout, tabla_reglas_sector_rs_callbacks


def crud_reglas_sector_layout(prefijo=""):
    return html.Div([
        html.P("Asigna sector segun empresa y bodega",
               style={"fontSize": "11px", "color": "var(--color-text-tertiary)",
                      "margin": "0 0 12px"}),

        html.Div([
            boton_exportar_plantilla_rs_layout(prefijo=prefijo),
            boton_cargar_excel_rs_layout(prefijo=prefijo),
            boton_exportar_reglas_bd_rs_layout(prefijo=prefijo),
            dbc.Button([html.I(className="fas fa-plus me-2"), "Nueva regla"],
                       id=f"{prefijo}rs-btn-nuevo", color="success", size="sm", n_clicks=0),
        ], style={"display": "flex", "gap": "8px", "marginBottom": "14px"}),

        tabla_reglas_sector_rs_layout(prefijo=prefijo),

        # Modal nuevo / editar
        dbc.Modal([
            dbc.ModalHeader(html.H5(id=f"{prefijo}rs-modal-titulo")),
            dbc.ModalBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Empresa", style={"fontSize": "12px"}),
                        dcc.Dropdown(id=f"{prefijo}rs-input-empresa",
                                     options=[], value=None,
                                     placeholder="Selecciona empresa...")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Bodega", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rs-input-bodega", type="text",
                                  placeholder="Ej: B01")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Sector", style={"fontSize": "12px"}),
                        dbc.Input(id=f"{prefijo}rs-input-sector", type="text",
                                  placeholder="Ej: HX1")
                    ], width=12, className="mb-3"),
                    dbc.Col([
                        html.Label("Activo", style={"fontSize": "12px"}),
                        dcc.Dropdown(id=f"{prefijo}rs-input-activo",
                                     options=[{"label": "Si", "value": 1},
                                              {"label": "No", "value": 0}],
                                     value=1, clearable=False)
                    ], width=12, className="mb-3"),
                ])
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}rs-btn-cancelar",
                           color="secondary", className="me-2"),
                boton_guardar_bd_rs_layout(prefijo=prefijo, id_sufijo="", label="Guardar"),
            ])
        ], id=f"{prefijo}rs-modal", is_open=False),

        html.Div(id=f"{prefijo}rs-feedback",
                 style={"marginTop": "8px", "fontSize": "13px"}),

        dcc.Store(id=f"{prefijo}rs-store-id-seleccionado"),
    ])


def crud_reglas_sector_callbacks(app, prefijo=""):
    orquestador = OrquestadorReglasSectorRs()
    orquestador_carga = OrquestadorCargaReglasRs()
    orquestador_exportar = OrquestadorExportarReglasBdRs()

    boton_exportar_plantilla_rs_callbacks(app, prefijo=prefijo)
    boton_cargar_excel_rs_callbacks(app, prefijo=prefijo,
                                    orquestador=orquestador_carga,
                                    orquestador_bd=orquestador)
    boton_guardar_bd_rs_individual_callbacks(app, prefijo=prefijo,
                                             id_sufijo="",
                                             orquestador=orquestador)
    boton_exportar_reglas_bd_rs_callbacks(app, prefijo=prefijo,
                                          orquestador=orquestador_exportar)

    tabla_reglas_sector_rs_callbacks(
        app, prefijo=prefijo, orquestador=orquestador,
        refresh_inputs=[
            (f"{prefijo}bgbdrs-store-resultado", "data"),
            (f"{prefijo}rs-store-cargar-excel-ok", "data"),
            (f"{prefijo}rs-btn-nuevo", "n_clicks"),
        ]
    )

    # Callback — abrir/cerrar modal nuevo/editar
    @app.callback(
        dash.Output(f"{prefijo}rs-input-empresa", "options"),
        dash.Output(f"{prefijo}rs-modal", "is_open"),
        dash.Output(f"{prefijo}rs-modal-titulo", "children"),
        dash.Output(f"{prefijo}rs-input-empresa", "value"),
        dash.Output(f"{prefijo}rs-input-bodega", "value"),
        dash.Output(f"{prefijo}rs-input-sector", "value"),
        dash.Output(f"{prefijo}rs-input-activo", "value"),
        dash.Output(f"{prefijo}rs-input-empresa", "disabled"),
        dash.Output(f"{prefijo}rs-input-bodega", "disabled"),
        dash.Output(f"{prefijo}rs-store-id-seleccionado", "data"),
        dash.Input(f"{prefijo}rs-btn-nuevo", "n_clicks"),
        dash.Input(f"{prefijo}rs-btn-cancelar", "n_clicks"),
        dash.Input(f"{prefijo}trs-btn-editar-sel", "n_clicks"),
        dash.State(f"{prefijo}trs-store-fila-seleccionada", "data"),
        prevent_initial_call=True
    )
    def controlar_modal(n_nuevo, n_cancelar, n_editar, fila_sel):
        opciones = [{"label": e, "value": e}
                    for e in orquestador.obtener_empresas_unicas()]
        triggered = dash.callback_context.triggered_id

        if triggered == f"{prefijo}rs-btn-nuevo":
            return opciones, True, "Nueva regla", None, "", "", 1, False, False, None

        if triggered == f"{prefijo}rs-btn-cancelar":
            return (dash.no_update, False,) + (dash.no_update,) * 8

        if triggered == f"{prefijo}trs-btn-editar-sel":
            if not fila_sel:
                raise dash.exceptions.PreventUpdate
            r = fila_sel
            return (opciones, True, "Editar regla",
                    r["empresa"], r["bodega"], r["sector"], r["activo"],
                    True, True, r["id"])

        raise dash.exceptions.PreventUpdate
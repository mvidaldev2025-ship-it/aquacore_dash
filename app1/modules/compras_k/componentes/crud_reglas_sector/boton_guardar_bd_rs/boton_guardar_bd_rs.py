# modules/compras_k/componentes/crud_reglas_sector/boton_guardar_bd_rs/boton_guardar_bd_rs.py
from dash import html, dcc, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import dash


def boton_guardar_bd_rs_layout(prefijo="", id_sufijo="", label="Guardar en BD"):
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-save me-2"), label
        ], id=f"{prefijo}bgbdrs{id_sufijo}-btn-guardar", color="dark", size="sm", n_clicks=0),

        dcc.Loading(
            type="circle", fullscreen=True,
            style={"backgroundColor": "rgba(255,255,255,0.7)"},
            children=html.Div(id=f"{prefijo}bgbdrs{id_sufijo}-loading-output")
        ),

        dbc.Modal([
            dbc.ModalHeader([
                html.I(className="fas fa-exclamation-triangle me-2 text-warning"),
                html.H5("Confirmar guardado")
            ]),
            dbc.ModalBody([
                html.Div(id=f"{prefijo}bgbdrs{id_sufijo}-resumen")
            ]),
            dbc.ModalFooter([
                dbc.Button("Cancelar", id=f"{prefijo}bgbdrs{id_sufijo}-btn-cancelar",
                           color="secondary", className="me-2"),
                dbc.Button([
                    html.I(className="fas fa-check me-2"), "Confirmar"
                ], id=f"{prefijo}bgbdrs{id_sufijo}-btn-confirmar", color="success")
            ])
        ], id=f"{prefijo}bgbdrs{id_sufijo}-modal", is_open=False),

        html.Div(id=f"{prefijo}bgbdrs{id_sufijo}-feedback",
                 style={"marginTop": "8px", "fontSize": "13px"}),

        dcc.Store(id=f"{prefijo}bgbdrs{id_sufijo}-trigger"),
        dcc.Store(id=f"{prefijo}bgbdrs{id_sufijo}-store-resultado"),

    ], style={"display": "inline-block"})


def boton_guardar_bd_rs_individual_callbacks(app, prefijo="", id_sufijo="", orquestador=None):

    @app.callback(
        Output(f"{prefijo}bgbdrs{id_sufijo}-modal", "is_open"),
        Output(f"{prefijo}bgbdrs{id_sufijo}-resumen", "children"),
        Output(f"{prefijo}bgbdrs{id_sufijo}-trigger", "data"),
        Input(f"{prefijo}bgbdrs{id_sufijo}-btn-guardar", "n_clicks"),
        Input(f"{prefijo}bgbdrs{id_sufijo}-btn-cancelar", "n_clicks"),
        Input(f"{prefijo}bgbdrs{id_sufijo}-btn-confirmar", "n_clicks"),
        State(f"{prefijo}rs-store-id-seleccionado", "data"),
        State(f"{prefijo}rs-input-empresa", "value"),
        State(f"{prefijo}rs-input-bodega", "value"),
        State(f"{prefijo}rs-input-sector", "value"),
        State(f"{prefijo}rs-input-activo", "value"),
        State(f"{prefijo}bgbdrs{id_sufijo}-modal", "is_open"),
        prevent_initial_call=True
    )
    def controlar_modal(n_guardar, n_cancelar, n_confirmar,
                        id_sel, empresa, bodega, sector, activo, modal_open):
        triggered = callback_context.triggered_id

        if triggered == f"{prefijo}bgbdrs{id_sufijo}-btn-guardar":
            if not all([empresa, bodega, sector]):
                return False, "Complete empresa, bodega y sector.", dash.no_update
            resumen = html.Div([
                html.P(f"Empresa: {empresa}"),
                html.P(f"Bodega: {bodega}"),
                html.P(f"Sector: {sector}"),
                html.P("Se insertará o actualizará el registro.",
                       className="text-muted small")
            ])
            return True, resumen, dash.no_update

        elif triggered == f"{prefijo}bgbdrs{id_sufijo}-btn-cancelar":
            return False, dash.no_update, dash.no_update

        elif triggered == f"{prefijo}bgbdrs{id_sufijo}-btn-confirmar":
            datos = [{
                "empresa": empresa,
                "bodega":  bodega,
                "sector":  sector,
                "activo":  activo if activo is not None else 1
            }]
            return False, dash.no_update, datos

        return modal_open, dash.no_update, dash.no_update

    @app.callback(
        Output(f"{prefijo}bgbdrs{id_sufijo}-feedback", "children"),
        Output(f"{prefijo}bgbdrs{id_sufijo}-loading-output", "children"),
        Output(f"{prefijo}bgbdrs{id_sufijo}-store-resultado", "data"),
        Input(f"{prefijo}bgbdrs{id_sufijo}-trigger", "data"),
        prevent_initial_call=True
    )
    def ejecutar_guardado(datos):
        if not datos:
            return dash.no_update, dash.no_update, dash.no_update
        try:
            msg = orquestador.guardar(datos)
            records = orquestador.obtener_todos()
            records = [{**r, "__row_id": i} for i, r in enumerate(records)]
            return html.Span(msg, style={"color": "green"}), "Completado", records
        except Exception as e:
            return html.Span(f"Error: {str(e)}", style={"color": "red"}), \
                f"Error: {str(e)}", dash.no_update
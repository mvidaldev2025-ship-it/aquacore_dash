# modules/compras_k/componentes/crud_reglas_categoria/boton_guardar_bd_rc/boton_guardar_bd_rc.py
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash


def boton_guardar_bd_rc_layout(prefijo="", id_sufijo="", label="Guardar"):
    """id_sufijo permite usar este boton dos veces en la misma pagina
    (uno para guardar individual desde el modal de edicion, otro para masivo)."""
    return html.Div([
        dbc.Button([html.I(className="fas fa-save me-2"), label],
                   id=f"{prefijo}bgbdrc-btn-guardar{id_sufijo}", color="dark", size="sm", n_clicks=0),
        dcc.Loading(type="circle", fullscreen=True,
                    style={"backgroundColor": "rgba(255,255,255,0.7)"},
                    children=html.Div(id=f"{prefijo}bgbdrc-loading-output{id_sufijo}")),
        html.Div(id=f"{prefijo}bgbdrc-feedback{id_sufijo}", style={"marginTop": "8px", "fontSize": "13px"}),
    ], style={"display": "inline-block"})


def boton_guardar_bd_rc_individual_callbacks(app, prefijo="", orquestador=None):
    """Guarda una regla (nuevo o editar) tomando datos del formulario."""
    @app.callback(
        Output(f"{prefijo}bgbdrc-feedback", "children"),
        Output(f"{prefijo}rc-store-id-seleccionado", "data", allow_duplicate=True),
        Input(f"{prefijo}bgbdrc-btn-guardar", "n_clicks"),
        State(f"{prefijo}rc-input-empresa", "value"),
        State(f"{prefijo}rc-input-categoria", "value"),
        State(f"{prefijo}rc-input-transaccion", "value"),
        State(f"{prefijo}rc-input-producto", "value"),
        State(f"{prefijo}rc-input-cat-compras", "value"),
        State(f"{prefijo}rc-input-cat-reporte", "value"),
        State(f"{prefijo}rc-input-activo", "value"),
        State(f"{prefijo}rc-input-tipo-empresa", "value"),
        State(f"{prefijo}rc-store-id-seleccionado", "data"),
        prevent_initial_call=True
    )
    def guardar(n, empresa, categoria, transaccion, producto, cat_compras, cat_reporte, activo, tipo_empresa, id_sel):
        if not n:
            raise dash.exceptions.PreventUpdate
        if not empresa or not producto:
            return html.Span("Empresa y Producto son obligatorios.", style={"color": "red"}), dash.no_update
        datos = {
            "empresa": empresa, "categoria": categoria or "", "transaccion": transaccion or "",
            "producto": producto, "categoria_compras": cat_compras or "",
            "categoria_reporte": cat_reporte or "", "activo": activo,
            "tipo_empresa": tipo_empresa or ""
        }
        msg = orquestador.guardar_una(id_sel, datos)
        return html.Span(msg, style={"color": "green"}), None



def boton_guardar_bd_rc_masivo_callbacks(app, prefijo="", orquestador=None):
    """Guarda el preview cargado por Excel."""
    @app.callback(
        Output(f"{prefijo}bgbdrc-feedback-masivo", "children"),
        Output(f"{prefijo}rc-store-cargar-excel-ok", "data"),
        Input(f"{prefijo}bgbdrc-btn-guardar-masivo", "n_clicks"),
        State(f"{prefijo}bcerc-store-preview", "data"),
        prevent_initial_call=True
    )
    def guardar_masivo(n, preview_data):
        if not n or not preview_data:
            raise dash.exceptions.PreventUpdate
        try:
            msg = orquestador.guardar_masivo(preview_data)
            return html.Span(msg, style={"color": "green"}), {"ok": True}
        except Exception as e:
            return html.Span(f"Error: {str(e)}", style={"color": "red"}), dash.no_update
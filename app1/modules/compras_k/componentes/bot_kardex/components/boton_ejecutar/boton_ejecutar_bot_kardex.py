# modules/compras_k/componentes/bot_kardex/components/boton_ejecutar/boton_ejecutar_bot_kardex.py
from dash import html, Input, Output, State
import dash_bootstrap_components as dbc
import dash

_bot_kardex = None


def boton_ejecutar_bot_kardex_layout():
    return html.Div([
        dbc.Button([
            html.I(className="fas fa-play me-2"),
            "Ejecutar bot"
        ], id="bk-btn-ejecutar", color="primary", size="sm"),
    ])


def boton_ejecutar_bot_kardex_callbacks(app):

    @app.callback(
        Output("bk-btn-ejecutar", "disabled"),
        Output("bk-log", "children"),
        Output("bk-badge-consola", "children"),
        Output("bk-badge-consola", "color"),
        Output("bk-interval", "disabled"),
        Input("bk-btn-ejecutar", "n_clicks"),
        State("bk-switch-auto", "value"),
        State("bk-input-usuario", "value"),
        State("bk-input-password", "value"),
        State("bk-dd-empresas", "value"),
        State("bk-fecha-desde", "value"),
        State("bk-fecha-hasta", "value"),
        prevent_initial_call=True
    )
    def ejecutar_bot(n, login_auto, usuario, password,
                     empresas, fecha_desde, fecha_hasta):
        global _bot_kardex

        if not empresas or not fecha_desde or not fecha_hasta:
            return False, "⚠ Selecciona empresas y fechas.", "Sin ejecutar", "secondary", True

        if login_auto and (not usuario or not password):
            return False, "⚠ Completa usuario y contraseña.", "Sin ejecutar", "secondary", True

        try:
            from modules.compras_k.componentes.bot_kardex.logic.orquestador_bot_kardex import OrquestadorBotKardex
            _bot_kardex = OrquestadorBotKardex(
                empresas=empresas,
                fecha_desde=fecha_desde,
                fecha_hasta=fecha_hasta,
                usuario=usuario,
                password=password,
                login_auto=login_auto
            )
            _bot_kardex.ejecutar()
            return True, "▶ Bot Kardex iniciado...", "Ejecutando", "warning", False

        except Exception as e:
            return False, f"✗ Error: {str(e)}", "Error", "danger", True

    @app.callback(
        Output("bk-log", "children", allow_duplicate=True),
        Output("bk-badge-consola", "children", allow_duplicate=True),
        Output("bk-badge-consola", "color", allow_duplicate=True),
        Output("bk-btn-ejecutar", "disabled", allow_duplicate=True),
        Output("bk-progress", "value"),
        Output("bk-interval", "disabled", allow_duplicate=True),
        Input("bk-interval", "n_intervals"),
        prevent_initial_call=True
    )
    def actualizar_log(n):
        global _bot_kardex

        if not _bot_kardex:
            return dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, True

        log = [html.Div(l) for l in _bot_kardex.log]
        total = len(_bot_kardex.log)
        progreso = min(total * 5, 95)

        if _bot_kardex.terminado:
            return log, "Completado", "success", False, 100, True

        return log, "Ejecutando", "warning", dash.no_update, progreso, False
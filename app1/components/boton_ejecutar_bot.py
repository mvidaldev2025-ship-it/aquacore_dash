# components/boton_ejecutar_bot.py
from dash import html, Input, Output, State
import dash_bootstrap_components as dbc
import dash

_bot_cxp    = None
_bot_cheques = None


def boton_ejecutar_bot_layout():
    return html.Div([
        html.Div([
            html.Span("Ejecuta CxP primero y luego Cheques de forma secuencial.",
                      style={"fontSize": "12px",
                             "color": "var(--color-text-secondary)"}),
        ], style={"flex": "1"}),
        dbc.Button([
            html.I(className="fas fa-play me-2"),
            "Ejecutar"
        ], id="bot-btn-ejecutar", color="primary",
           style={"whiteSpace": "nowrap"})
    ], style={"display": "flex", "alignItems": "center",
              "gap": "12px",
              "background": "var(--color-background-primary)",
              "border": "0.5px solid var(--color-border-tertiary)",
              "borderRadius": "var(--border-radius-lg)",
              "padding": "12px 14px"})


def boton_ejecutar_bot_callbacks(app):

    @app.callback(
       Output("bot-btn-ejecutar", "disabled"),
       Output("bot-log-cxp", "children"),
       Output("bot-log-che", "children", allow_duplicate=True),
       Input("bot-btn-ejecutar", "n_clicks"),
       State("bot-switch-auto", "value"),
       State("bot-input-usuario", "value"),
       State("bot-input-password", "value"),
       State("bot-dd-empresas-cxp", "value"),
       State("bot-fecha-desde-cxp", "value"),
       State("bot-fecha-hasta-cxp", "value"),
       State("bot-dd-empresas-che", "value"),
       State("bot-fecha-desde-che", "value"),
       State("bot-fecha-hasta-che", "value"),
       prevent_initial_call=True
       )
    
    def ejecutar_bot(n, login_auto, usuario, password,
                     empresas_cxp, fecha_desde_cxp, fecha_hasta_cxp,
                     empresas_che, fecha_desde_che, fecha_hasta_che):
        global _bot_cxp, _bot_cheques

        if not n:
            return dash.no_update, dash.no_update, dash.no_update

        tiene_cxp = empresas_cxp and fecha_desde_cxp and fecha_hasta_cxp
        tiene_che = empresas_che and fecha_desde_che and fecha_hasta_che

        if not tiene_cxp and not tiene_che:
            return False, "⚠ Selecciona empresas y fechas en al menos un panel.", dash.no_update

        if login_auto and (not usuario or not password):
            return False, "⚠ Completa usuario y contraseña.", dash.no_update

        _bot_cxp = None
        _bot_cheques = None

        try:
            if tiene_cxp:
                from modules.cuentas_pagar.bot.logic.orquestador_bot import OrquestadorBot
                _bot_cxp = OrquestadorBot(
                    empresas=empresas_cxp,
                    fecha_desde=fecha_desde_cxp,
                    fecha_hasta=fecha_hasta_cxp,
                    usuario=usuario,
                    password=password,
                    login_auto=login_auto
                )
                _bot_cxp.ejecutar()
                return True, "▶ Bot CxP iniciado...", dash.no_update

            # Solo Che — arrancar directo
            from modules.cuentas_pagar.bot.logic.orquestador_cheques import OrquestadorCheques
            _bot_cheques = OrquestadorCheques(
                empresas=empresas_che,
                fecha_desde=fecha_desde_che,
                fecha_hasta=fecha_hasta_che,
                usuario=usuario,
                password=password,
                login_auto=login_auto
            )
            _bot_cheques.ejecutar()
            return True, dash.no_update, "▶ Bot Cheques iniciado..."

        except Exception as e:
            return False, f"✗ Error: {str(e)}", dash.no_update


    @app.callback(
        Output("bot-log-cxp", "children", allow_duplicate=True),
        Output("bot-log-che", "children"),
        Output("bot-btn-ejecutar", "disabled", allow_duplicate=True),
        Input("bot-interval-log", "n_intervals"),
        State("bot-switch-auto", "value"),
        State("bot-input-usuario", "value"),
        State("bot-input-password", "value"),
        State("bot-dd-empresas-che", "value"),
        State("bot-fecha-desde-che", "value"),
        State("bot-fecha-hasta-che", "value"),
        prevent_initial_call=True
    )
    def actualizar_log(n, login_auto, usuario, password,
                       empresas_che, fecha_desde_che, fecha_hasta_che):
        global _bot_cxp, _bot_cheques

        log_cxp = dash.no_update
        log_che = dash.no_update
        btn     = dash.no_update

        # Actualizar log CxP
        if _bot_cxp:
            log_cxp = [html.Div(l) for l in _bot_cxp.log]

            # CxP terminó — arrancar Cheques
            if _bot_cxp.terminado and _bot_cheques is None:
                if empresas_che and fecha_desde_che and fecha_hasta_che:
                    from modules.cuentas_pagar.bot.logic.orquestador_cheques import OrquestadorCheques
                    _bot_cheques = OrquestadorCheques(
                        empresas=empresas_che,
                        fecha_desde=fecha_desde_che,
                        fecha_hasta=fecha_hasta_che,
                        usuario=usuario,
                        password=password,
                        login_auto=login_auto
                    )
                    _bot_cheques.ejecutar()
                    log_che = [html.Div("▶ Bot Cheques iniciado...")]
                else:
                    # No hay config de cheques — terminar
                    btn = False

        # Actualizar log Cheques
        if _bot_cheques:
            log_che = [html.Div(l) for l in _bot_cheques.log]
            if _bot_cheques.terminado:
                btn = False

        return log_cxp, log_che, btn

    @app.callback(
        Output("shutdown-handler", "children", allow_duplicate=True),
        Input("btn-confirmar-cierre", "n_clicks"),
        prevent_initial_call=True
    )
    def cerrar_bots(n):
        global _bot_cxp, _bot_cheques
        if n:
            if _bot_cxp:
                _bot_cxp.navegador.cerrar()
            if _bot_cheques:
                _bot_cheques.navegador.cerrar()
        return ""
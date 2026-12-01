# components/finanzas/cuentas_pagar/bot/tab_bot.py
from dash import html, dcc
import dash_bootstrap_components as dbc
from modules.cuentas_pagar.bot.components.panel_login_bot import panel_login_bot_layout
from modules.cuentas_pagar.bot.components.panel_cxp_bot import panel_cxp_bot_layout
from modules.cuentas_pagar.bot.components.panel_cheques_bot import panel_cheques_bot_layout
from components.boton_ejecutar_bot import boton_ejecutar_bot_layout


def tab_bot_layout():
    return dbc.Container([

        # Panel login
        html.Div(panel_login_bot_layout(), className="mb-3 mt-3"),

        # Paneles CxP y Cheques
        dbc.Row([
            dbc.Col(panel_cxp_bot_layout(), width=6),
            dbc.Col(panel_cheques_bot_layout(), width=6),
        ], className="mb-3"),

        # Botón ejecutar — componente independiente
        html.Div(boton_ejecutar_bot_layout(), className="mb-3"),

        dcc.Interval(id="bot-interval-log", interval=1500, n_intervals=0),
        dcc.Store(id="bot-store-estado"),

    ], fluid=True)
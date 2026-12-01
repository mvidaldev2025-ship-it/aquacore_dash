# modules/compras_k/componentes/bot_kardex/layout.py
from dash import html, dcc
import dash_bootstrap_components as dbc
from modules.compras_k.componentes.bot_kardex.components.panel_login.panel_login import panel_login_layout
from modules.compras_k.componentes.bot_kardex.components.panel_empresas.panel_empresas import panel_empresas_layout
from modules.compras_k.componentes.bot_kardex.components.panel_fechas.panel_fechas import panel_fechas_layout
from modules.compras_k.componentes.bot_kardex.components.panel_consola.panel_consola import panel_consola_layout
from modules.compras_k.componentes.bot_kardex.components.switch_modo_completo.switch_modo_completo import switch_modo_completo_layout
from modules.compras_k.componentes.bot_kardex.components.boton_ejecutar.boton_ejecutar_bot_kardex import boton_ejecutar_bot_kardex_layout


def bot_kardex_layout():
    return html.Div([
        dcc.Store(id="bk-store-log"),
        dcc.Store(id="bk-store-estado"),
        dcc.Interval(id="bk-interval", interval=1000, n_intervals=0, disabled=True),

        dbc.Row([
            dbc.Col(panel_login_layout(), width=6),
            dbc.Col(panel_empresas_layout(), width=6),
        ], className="g-3 mb-3", style={"alignItems": "stretch"}),

        dbc.Row([
            dbc.Col(panel_fechas_layout(), width=6),
            dbc.Col(switch_modo_completo_layout(), width=6),
        ], className="g-3 mb-3", style={"alignItems": "stretch"}),

        dbc.Row([
            dbc.Col(panel_consola_layout(), width=12),
        ], className="g-3 mb-3"),

        dbc.Row([
            dbc.Col(boton_ejecutar_bot_kardex_layout(), width=12),
        ], className="mb-3"),

    ], style={"padding": "16px"})
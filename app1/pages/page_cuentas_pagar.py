# pages/page_cuentas_pagar.py
import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from modules.cuentas_pagar.bot.components.crud_empresas_bot import crud_empresas_bot_layout
from modules.cuentas_pagar.bot.components.tab_bot import tab_bot_layout

dash.register_page(__name__, path='/cuentas-pagar', name='Cuentas por Pagar')


def layout():
    return dbc.Container([
        # Header
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.I(className="fas fa-money-check-dollar fa-2x text-primary mb-2"),
                    html.H2("Cuentas por Pagar", className="fw-bold text-primary"),
                    html.P("Cuentas por pagar",
                           className="text-muted")
                ], className="mb-3")
            ])
        ]),
        html.Hr(),
        dbc.Tabs([

            # TAB 1 - Bot de descarga
            dbc.Tab(label="Bot Descarga", tab_id="tab-bot",
                    children=[tab_bot_layout()    
                    ]),

            # TAB 2 - Carga y BD
            dbc.Tab(label="Carga de datos", tab_id="tab-carga",
                    children=[
                        dbc.Container([
                            html.Div([
                                html.I(className="fas fa-upload fa-3x text-muted mb-3"),
                                html.H4("Carga de datos en construcción",
                                        className="text-muted"),
                            ], className="text-center mt-5")
                        ], fluid=True)
                    ]),

            # TAB 3 - Dashboard
            dbc.Tab(label="Dashboard", tab_id="tab-dashboard",
                    children=[
                        dbc.Container([
                            html.Div([
                                html.I(className="fas fa-chart-bar fa-3x text-muted mb-3"),
                                html.H4("Dashboard en construcción",
                                        className="text-muted"),
                            ], className="text-center mt-5")
                        ], fluid=True)
                    ]),



        ], id="tabs-cuentas-pagar", active_tab="tab-bot"),
    ], fluid=True, className="py-4")
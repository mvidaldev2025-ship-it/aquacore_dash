import dash
from dash import html
import dash_bootstrap_components as dbc
from modules.compras_k.componentes.crud_proveedores.crud_proveedores import crud_proveedores_layout
from modules.compras_k.componentes.crud_reglas_categoria.crud_reglas_categoria import crud_reglas_categoria_layout
from modules.compras_k.componentes.carga_datos.tab_carga_kardex import tab_carga_kardex_layout
from modules.compras_k.componentes.dashboard_reporte.dashboard_reporte import dashboard_reporte_layout
from modules.compras_k.componentes.crud_reglas_sector.crud_reglas_sector import crud_reglas_sector_layout
from modules.compras_k.componentes.bot_kardex.layout_bot_descarga_kardex import bot_kardex_layout


dash.register_page(__name__, path='/kardex', name='Kardex')

def layout():
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    #html.I(className="fas fa-file-invoice fa-2x text-primary mb-2"),
                    html.I(className="fas fa-file-invoice text-primary me-2"),
                    #html.H2("Kardex Valorizado", className="fw-bold text-primary"),
                    html.H5("Kardex Valorizado", className="fw-bold text-primary d-inline mb-0"),
                    #html.P("Carga, procesa y analiza los kardex contables por empresa",
                           #className="text-muted")
                    html.Span(" — Carga, procesa y analiza los kardex contables por empresa",
                              className="text-muted ms-1", style={"fontSize": "12px"}),
                #], className="mb-3")
                ], className="mb-1")
            ])
        ]),
        html.Hr(),
        dbc.Tabs([
            dbc.Tab(label="Bot Descarga", tab_id="tab-bot",
                    children=[
                        bot_kardex_layout()
                        ]),
            dbc.Tab(label="Carga & Tabla", tab_id="tab-carga",
                    children=[
                        tab_carga_kardex_layout(prefijo="kardex-cd-")
                        ]),
            dbc.Tab(label="Dashboard & Reporte", tab_id="tab-dashboard",
                    children=[
                        dashboard_reporte_layout(prefijo="kardex-dr-")
                        ]),
            dbc.Tab(label="Configuracion", tab_id="tab-config",
                    children=[
                        dbc.Container([
                            html.Div(style={"height": "16px"}),
                            dbc.Tabs([
                                dbc.Tab(label="Proveedores", tab_id="subtab-prov",
                                        children=[
                                            html.Div(style={"height": "12px"}),
                                            crud_proveedores_layout(prefijo="kardex-")
                                        ]),
                                dbc.Tab(label="Reglas de categoria", tab_id="subtab-rc",
                                        children=[
                                            html.Div(style={"height": "12px"}),
                                            crud_reglas_categoria_layout(prefijo="kardex-rc-")
                                        ]),
                                dbc.Tab(label="Reglas de sector", tab_id="subtab-rs",
                                        children=[
                                            html.Div(style={"height": "12px"}),
                                            crud_reglas_sector_layout(prefijo="kardex-rs-")
                                        ]),
                            ], id="subtabs-config", active_tab="subtab-prov"),
                        ], fluid=True)
                    ]),
        ], id="tabs-kardex", active_tab="tab-bot"),
    ], fluid=True, className="py-4")
import dash
from dash import html, Input, Output, State
import dash_bootstrap_components as dbc

from components.boton_cargar import boton_cargar_layout
from components.boton_exportar import boton_exportar_layout
from components.boton_guardar_db import boton_guardar_bd_layout
from components.crud_estandares import crud_estandares_layout
from components.crud_estandares_curva import crud_estandares_curva_layout
from components.crud_costo_ap import crud_costo_ap_layout
from components.crud_precios_camaron import crud_precios_camaron_layout
from components.crud_precio_balanceado import crud_precio_balanceado_layout
from modules.cuentas_pagar.bot.components.crud_empresas_bot import crud_empresas_bot_layout
from components.grid import grid_layout
from components.switch_modo_lote_liq import switch_modo_lote_liq_layout
from components.boton_guardar_lote_liq import boton_guardar_lote_liq_layout
from components.parametros_proyeccion.pp_crud import pp_crud_layout

from dash import dcc

dash.register_page(__name__, path='/gestion-datos', name='Gestión de Datos')


TABS_VALIDAS = {"tab-carga", "tab-historicos", "tab-factor-k", "tab-precios-bal",
                "tab-precios-cam", "tab-estandares", "tab-estandar-curva",
                "tab-costo-ap", "tab-params-proy"}   # tab-config (Empresas Bot) bloqueada


# Empresas Bot: solo rol admin puede entrar; los demás la ven con candado.
# Se dispara al renderizar la página (Input del id de las tabs).
@dash.callback(
    Output("tab-empresas-bot", "disabled"),
    Output("tab-empresas-bot", "label"),
    Input("tabs-gestion-datos", "id"),
    State("session-store", "data"),
)
def permisos_empresas_bot(_, session):
    es_admin = bool(session) and session.get("rol") == "admin"
    if es_admin:
        return False, "Empresas Bot"
    return True, "Empresas Bot 🔒"


def layout(tab=None, **kwargs):
    active_tab = tab if tab in TABS_VALIDAS else "tab-carga"
    return dbc.Container([
        # Header
        #dbc.Row([
         #   dbc.Col([
          #      html.Div([
           #         html.I(className="fas fa-database fa-2x text-primary mb-2"),
            #        html.H2("Gestión de Datos", className="fw-bold text-primary"),
             #       html.P("Administración de datos, parámetros y tablas de referencia",
              #             className="text-muted")
               # ], className="mb-3")
            #])
        #]),
        #html.Hr(),
        dbc.Tabs([
            dbc.Tab(label="Carga Semanal", tab_id="tab-carga",
                    children=[
                        dbc.Container([
                            dbc.Row([
                                dbc.Col([
                                    boton_cargar_layout(
                                        prefijo="costos-",
                                        multiple=False, 
                                        mostrar_switch_visibles=True,
                                        mostrar_switch_primera=False,
                                        mostrar_checklist=True
                                        ),
                                    boton_exportar_layout(prefijo="costos-"),
                                    boton_guardar_bd_layout(prefijo="costos-"),
                                    ],className="d-flex gap-2 my-3")
                                ]),
                            dbc.Row([
                                dbc.Col([
                                    switch_modo_lote_liq_layout(),
                                    boton_guardar_lote_liq_layout(),
                                    ],className="d-flex gap-2 mb-3 align-items-center")
                                ]),
                            dbc.Row([
                                dbc.Col([
                                    grid_layout(
                                        prefijo="costos-",
                                        store_entrada_id="costos-store-resultado",
                                        fixed_first_n=4,
                                        altura="600px",
                                        tema="ag-theme-alpine",
                                        color_header="#1a1a2e",
                                        color_header_texto="white"
                                        )
                                    ])
                                ]),
                                dcc.Store(id="costos-store-resultado"),
                                dcc.Store(id="costos-store-editado"),
                                dcc.Store(id="costos-store-selected"),
                                dcc.Store(id="costos-store-meta"),

                        ], fluid=True)
                    ]),
            dbc.Tab(label="Históricos", tab_id="tab-historicos",
                    children=[
                        dbc.Container([
                            html.Div([
                                html.I(className="fas fa-history fa-3x text-muted mb-3"),
                                html.H4("Históricos en construcción",
                                        className="text-muted"),
                            ], className="text-center mt-5")
                        ], fluid=True)
                    ]),
            dbc.Tab(label="Factor K", tab_id="tab-factor-k",
                    children=[
                        dbc.Container([
                            html.Div([
                                html.I(className="fas fa-sliders-h fa-3x text-muted mb-3"),
                                html.H4("Factor K en construcción",
                                        className="text-muted"),
                            ], className="text-center mt-5")
                        ], fluid=True)
                    ]),
            dbc.Tab(label="Precios Balanceado", tab_id="tab-precios-bal",
                    children=[
                        dbc.Container([
                            crud_precio_balanceado_layout(prefijo="gestion-")
                        ], fluid=True, className="mt-3")

                    ]),
            dbc.Tab(label="Precios Camarón", tab_id="tab-precios-cam",
                    children=[
                        dbc.Container([
                            crud_precios_camaron_layout(prefijo="gestion-")
                            ], fluid=True, className="mt-3")
                    ]),
            dbc.Tab(label="Estándares", tab_id="tab-estandares",
                    children=[
                        dbc.Container([
                            crud_estandares_layout(prefijo="gestion-")
                            ],fluid=True, className="mt-3")

                    ]),
            dbc.Tab(label="Estándar Curva", tab_id="tab-estandar-curva",
                    children=[
                        dbc.Container([
                            crud_estandares_curva_layout(prefijo="gestion-")
                         ], fluid=True, className="mt-3")
                        ]),
            dbc.Tab(label="Costo AP", tab_id="tab-costo-ap",
                    children=[
                        dbc.Container([
                            crud_costo_ap_layout(prefijo="gestion-")
                         ], fluid=True, className="mt-3")
                ]),
            dbc.Tab(label="Params. Proyección", tab_id="tab-params-proy",
                    children=[
                        dbc.Container([
                            pp_crud_layout(prefijo="gestion-pp-")
                            ], fluid=True, className="mt-3")
                    ]),
            
            
            # TAB 4 - Configuración
            # Bloqueada por defecto; se desbloquea solo para rol admin (callback abajo)
            dbc.Tab(label="Empresas Bot 🔒", tab_id="tab-config", id="tab-empresas-bot",
                    disabled=True,
                    children=[
                        dbc.Container([
                            dbc.Row([
                                dbc.Col([
                                    html.Div([
                                        html.H5("Empresas del bot",
                                                className="mb-3 mt-3")
                                    ]),
                                    crud_empresas_bot_layout(prefijo="gestion-eb-")
                                ])
                            ], className="mt-3")
                        ], fluid=True)
                    ]),
        ], id="tabs-gestion-datos", active_tab=active_tab),
    ], fluid=True, className="py-4")

try:
    #_test = crud_params_proy_layout(prefijo="gestion_estimadores-")
    print("=== crud_params_proy_layout OK ===")
except Exception as e:
    import traceback
    print(f"=== ERROR layout: {e} ===")
    traceback.print_exc()
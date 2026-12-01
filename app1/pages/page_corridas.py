# modules/corridas/page_corridas.py
import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from components.boton_cargar import boton_cargar_layout
from components.boton_exportar import boton_exportar_layout
from components.grid import grid_layout
from components.boton_cargar_doble import boton_cargar_doble_layout

dash.register_page(__name__, path='/corridas', name='Corridas')

TABS_VALIDAS = {"tab-datos", "tab-llenado"}


def layout(tab=None, **kwargs):
    active_tab = tab if tab in TABS_VALIDAS else "tab-datos"
    return dbc.Container([
        # Header
       # dbc.Row([
        #    dbc.Col([
         #       html.Div([
          #          html.I(className="fas fa-running fa-2x text-primary mb-2"),
           #         html.H2("Gestión de Corridas", className="fw-bold text-primary"),
            #        html.P("Carga y procesa archivos Excel de corridas",
             #              className="text-muted")
              #  ], className="mb-3")
           # ])
        #]),
        #html.Hr(),

        # TABS
        dbc.Tabs([
            # TAB 1 - Datos
            dbc.Tab(label="Carga & Datos", tab_id="tab-datos",
                    children=[
                        dbc.Container([
                            # Botones
                            dbc.Row([
                                dbc.Col([
                                    boton_cargar_layout(prefijo="corridas-", multiple=False,
                                                        mostrar_switch_visibles=True,mostrar_switch_primera=False,mostrar_checklist=True),
                                    boton_exportar_layout(prefijo="corridas-")
                                ], className="d-flex gap-2 my-3")
                            ]),
                            # Grid
                            dbc.Row([
                                dbc.Col([
                                    grid_layout(prefijo="corridas-",store_entrada_id="corridas-store-resultado",
                                                fixed_first_n=4, altura="600px",
                                                tema="ag-theme-alpine",
                                                color_header="#1a1a2e",
                                                color_header_texto="white")
                                ])
                            ]),
                            # Stores
                            dcc.Store(id="corridas-store-resultado"),
                            dcc.Store(id="corridas-store-editado"),
                            dcc.Store(id="corridas-store-selected"),
                            dcc.Store(id="corridas-store-meta"),
                        ], fluid=True)
                    ]),

            # TAB 2 - Dashboard (placeholder)
            dbc.Tab(label="Llenado de Plantilla", tab_id="tab-llenado",
                    children=[
                        dbc.Container([
                           dbc.Row([
                               dbc.Col([
                                   boton_cargar_doble_layout(prefijo="llenado-")                       
                            ], className="my-3")
                        ]),
                    ],fluid=True)
                    ]),
            ], id="tabs-corridas", active_tab=active_tab),
    ], fluid=True, className="py-4")

 
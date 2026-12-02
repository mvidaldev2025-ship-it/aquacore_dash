import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from components.filtros_cascada_3 import filtros_cascada_layout
from components.filtros_cascada_5 import filtros_cascada_5_layout
from components.boton_exportar import boton_exportar_layout
from components.grid import grid_layout

from components.filtros_graficas import filtros_graficas_layout
from components.widget_grafica import widget_grafica_layout
from components.panel_estandar import panel_estandar_layout

from components.panel_economico import panel_economico_layout

#-De las proyecciones
from components.proyecciones.tab_proyecciones import tab_proyecciones_layout

#-Del planificador
from modules.control_costos.planificador.planificador import planificador_layout

#-de las proyecciones multiples
from modules.proyeccion_multiple.proyeccion_multiple import (
    proyeccion_multiple_layout
)


dash.register_page(__name__, path='/control-costos', name='Control de Costos')


TABS_VALIDAS = {"tab-tabular", "tab-reporte", "tab-analisis", "tab-seguimiento",
                "tab-simulador", "tab-proyecciones"}


def layout(tab=None, **kwargs):
    active_tab = tab if tab in TABS_VALIDAS else "tab-tabular"
    return dbc.Container([
        # Header
       # dbc.Row([
        #    dbc.Col([
         #       html.Div([
          #          html.I(className="fas fa-chart-line fa-2x text-primary mb-2"),
           #         html.H2("Control de Costos", className="fw-bold text-primary"),
            #        html.P("Seguimiento, análisis y proyecciones de costos por lote",
             #              className="text-muted")
              #  ], className="mb-3")
           # ])
        #]),
        html.Hr(),
        dbc.Tabs([
            # TAB 1 - Vista Tabular
            dbc.Tab(label="Vista Tabular", tab_id="tab-tabular",
                    children=[
                        dbc.Container([
                            dbc.Row([
                                dbc.Col([
                                    filtros_cascada_layout(prefijo="control-")
                                ], className="my-3")
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    boton_exportar_layout(prefijo="control-")
                                ], className="d-flex gap-2 mb-3")
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    grid_layout(
                                        prefijo="control-",
                                        store_entrada_id="control-store-resultado",
                                        fixed_first_n=4,
                                        altura="600px",
                                        tema="ag-theme-alpine",
                                        color_header="#1a1a2e",
                                        color_header_texto="white"
                                    )
                                ])
                            ]),
                            dcc.Store(id="control-store-resultado"),
                            dcc.Store(id="control-store-editado"),
                            dcc.Store(id="control-store-selected"),
                            dcc.Store(id="control-store-meta"),
                        ], fluid=True)
                    ]),

            # TAB 2 - Vista por Reporte
            dbc.Tab(label="Vista por Reporte", tab_id="tab-reporte",
                    children=[
                        dbc.Container([
                            dbc.Row([
                                dbc.Col([
                                    filtros_cascada_layout(prefijo="reporte-")
                                ], className="my-3")
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    html.Div(id="reporte-subtabs-container")
                                ])
                            ]),
                            dcc.Store(id="reporte-diccionario-store"),
                        ], fluid=True)
                    ]),

            # TAB 3 - Análisis
            dbc.Tab(label="Análisis", tab_id="tab-analisis",
                    children=[
                        dbc.Container([
                            dbc.Row([
                                dbc.Col([
                                    filtros_cascada_5_layout(prefijo="analisis-")
                                ], className="my-3")
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    html.Div(id="analisis-cards-container")
                                ])
                            ]),
                        ], fluid=True)
                    ]),

            # TAB 4 - Seguimiento
            dbc.Tab(label="Seguimiento", tab_id="tab-seguimiento",
                    children=[
                        dbc.Container([
                            # Filtros
                            dbc.Row([
                                dbc.Col([
                                    filtros_graficas_layout(prefijo="seg-")
                                ], className="my-3")
                            ]),
                            # Info corrida
                            html.Div(id="seg-info-corrida", className="mb-3"),
                            # Graficas + panel
                            dbc.Row([
                                dbc.Col([
                                    dbc.Row([
                                        dbc.Col([
                                            widget_grafica_layout(
                                                prefijo="seg-fca-",
                                                titulo="FCA")
                                        ], width=12, className="mb-3"),
                                        dbc.Col([
                                            widget_grafica_layout(
                                                prefijo="seg-gr-",
                                                titulo="Gramos promedio")
                                        ], width=12, className="mb-3"),
                                    ]),
                                    dbc.Row([
                                        dbc.Col([
                                            widget_grafica_layout(
                                                prefijo="seg-sob-",
                                                titulo="Sobrevivencia (%)")
                                        ], width=12, className="mb-3"),
                                        dbc.Col([
                                            widget_grafica_layout(
                                                prefijo="seg-cl-",
                                    titulo="Costo Libra")
                                        ], width=12, className="mb-3"),
                                    ]),
                                    
                                    dbc.Row([
                                        dbc.Col([
                                            widget_grafica_layout(prefijo="seg-lbha-", titulo="Lb camarón / Ha")
                                            ], width=12, className="mb-3"),
                                        dbc.Col([
                                            widget_grafica_layout(prefijo="seg-ct-", titulo="Costo Total")
                                            ], width=12, className="mb-3"),
                                        ]),

                                    dbc.Row([
                                        dbc.Col([
                                             widget_grafica_layout(prefijo="seg-anim-", titulo="Animales por m²")
                                             ], width=12, className="mb-3"),
                                        ]),

                                    dbc.Row([
                                        dbc.Col([
                                            widget_grafica_layout(prefijo="seg-dgr-", titulo="Δ Gramos semanal")
                                        ], width=12, className="mb-3"),
                                    ]),

                                    dbc.Row([
                                        dbc.Col([
                                            widget_grafica_layout(prefijo="seg-dlb-", titulo="Δ Lb/Ha semanal")
                                        ], width=12, className="mb-3"),
                                    ]),

                                    dbc.Row([
                                        dbc.Col([
                                            widget_grafica_layout(prefijo="seg-dfca-", titulo="Δ FCA semanal")
                                        ], width=12, className="mb-3"),
                                    ]),
                                ], width=9),
                                dbc.Col([
                                    panel_estandar_layout(prefijo="seg-"),
                                    panel_economico_layout(prefijo="seg-")
                                ], width=3),
                               
                            ]),
                        ], fluid=True)
                    ]),
 
            
            # TAB 4.1 - Tab de Planificador
            dbc.Tab(label="Simulador",tab_id="tab-simulador",
                    children=[
                        dbc.Container([
                            planificador_layout(prefijo="sim-")
                            ],fluid=True, className="mt-3")
                        ]),
            
            
            # TAB 5 - Proyecciones
            dbc.Tab(label="Proyecciones", tab_id="tab-proyecciones",
                    children=[
                        tab_proyecciones_layout(prefijo="cc-")
                        ]
                    ),
            
            # TAB 5.1 - Proyecciones Multiples
            dbc.Tab(label="Proyección Múltiple 🔒", tab_id="tab-proy-multiple",
                    disabled=True,
                    children=[
                        dbc.Container([
                            proyeccion_multiple_layout(prefijo="cc-")
                            ], fluid=True)
                        ]),

            # TAB 6 - Lotes Liquidados
            dbc.Tab(label="Lotes Liquidados 🔒", tab_id="tab-liquidados",
                    disabled=True,
                    children=[
                        dbc.Container([
                            html.Div([
                                html.I(className="fas fa-check-circle fa-3x text-muted mb-3"),
                                html.H4("Lotes liquidados en construcción",
                                        className="text-muted"),
                            ], className="text-center mt-5")
                        ], fluid=True)
                    ]),

        ], id="tabs-control-costos", active_tab=active_tab),
    ], fluid=True, className="py-4")
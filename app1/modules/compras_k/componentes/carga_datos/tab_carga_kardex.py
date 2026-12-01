from dash import html, dcc
import dash_bootstrap_components as dbc
from modules.compras_k.componentes.carga_datos.boton_cargar_excel_k.boton_cargar_excel_k import boton_cargar_excel_k_layout
from modules.compras_k.componentes.carga_datos.boton_exportar_k.boton_exportar_k import boton_exportar_k_layout
from modules.compras_k.componentes.carga_datos.boton_guardar_bd_k.boton_guardar_bd_k import boton_guardar_bd_k_layout
from modules.compras_k.componentes.carga_datos.grid_k.grid_k import grid_k_layout
from modules.compras_k.componentes.carga_datos.boton_consultar_bd_k.boton_consultar_bd_k import boton_consultar_bd_k_layout

def tab_carga_kardex_layout(prefijo=""):
    return dbc.Container([

        dbc.Row([
            dbc.Col([
                boton_cargar_excel_k_layout(prefijo=prefijo),
                boton_exportar_k_layout(prefijo=prefijo),
                boton_guardar_bd_k_layout(prefijo=prefijo),
                boton_consultar_bd_k_layout(prefijo=prefijo),
            ], className="d-flex gap-2 my-3")
        ]),

        dbc.Row([
            dbc.Col([
                grid_k_layout(
                    prefijo=prefijo,
                    store_entrada_id=f"{prefijo}store-resultado-k",
                )
            ])
        ]),

        dcc.Store(id=f"{prefijo}store-resultado-k"),
        dcc.Store(id=f"{prefijo}store-completo-k"),
        dcc.Store(id=f"{prefijo}store-selected"),
        dcc.Store(id=f"{prefijo}store-meta-k"),

    ], fluid=True)
# modules/compras_k/componentes/crud_proveedores/crud_proveedores.py
from dash import html
import dash_bootstrap_components as dbc

from modules.compras_k.componentes.crud_proveedores.boton_exportar_plantilla_k.boton_exportar_plantilla_k import boton_exportar_plantilla_k_layout, boton_exportar_plantilla_k_callbacks
from modules.compras_k.componentes.crud_proveedores.boton_cargar_excel_k.boton_cargar_excel_k import boton_cargar_excel_k_layout, boton_cargar_excel_k_callbacks
from modules.compras_k.componentes.crud_proveedores.boton_cargar_excel_k.orquestador_carga_proveedores_k import OrquestadorCargaProveedoresK
from modules.compras_k.componentes.crud_proveedores.boton_guardar_bd_k.boton_guardar_bd_k import boton_guardar_bd_k_layout, boton_guardar_bd_k_callbacks
from modules.compras_k.componentes.crud_proveedores.boton_guardar_bd_k.orquestador_proveedores_k import OrquestadorProveedoresK
from modules.compras_k.componentes.crud_proveedores.grid_k.grid_k import grid_k_layout, grid_k_callbacks


def crud_proveedores_layout(prefijo=""):
    return html.Div([
        html.P("Estandariza el nombre del proveedor por N. identificacion",
               style={"fontSize": "11px", "color": "var(--color-text-tertiary)", "margin": "0 0 12px"}),
        html.Div([
            boton_exportar_plantilla_k_layout(prefijo=prefijo),
            boton_cargar_excel_k_layout(prefijo=prefijo),
            boton_guardar_bd_k_layout(prefijo=prefijo),
        ], style={"display": "flex", "gap": "8px", "marginBottom": "14px"}),
        grid_k_layout(prefijo=prefijo, altura="400px"),
    ])


def crud_proveedores_callbacks(app, prefijo=""):
    orquestador_carga = OrquestadorCargaProveedoresK()
    orquestador_bd = OrquestadorProveedoresK()

    boton_exportar_plantilla_k_callbacks(app, prefijo=prefijo)
    boton_cargar_excel_k_callbacks(app, prefijo=prefijo, orquestador=orquestador_carga)
    boton_guardar_bd_k_callbacks(app, prefijo=prefijo, orquestador=orquestador_bd)
    grid_k_callbacks(
        app,
        prefijo=prefijo,
        store_entrada_id=f"{prefijo}bce-store-resultado",
        store_bd_id=f"{prefijo}bgbd-store-resultado"
    )
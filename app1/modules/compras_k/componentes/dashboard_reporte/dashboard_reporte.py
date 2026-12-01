# modules/compras_k/componentes/dashboard_reporte/dashboard_reporte.py
from dash import html
import dash_bootstrap_components as dbc

from modules.compras_k.componentes.dashboard_reporte.filtro_fechas.filtro_fechas import (
    filtro_fechas_layout, filtro_fechas_callbacks,
)
from modules.compras_k.componentes.dashboard_reporte.filtro_empresas.filtro_empresas import (
    filtro_empresas_layout, filtro_empresas_callbacks,
)
from modules.compras_k.componentes.dashboard_reporte.label_empresas_seleccionadas.label_empresas_seleccionadas import (
    label_empresas_seleccionadas_layout, label_empresas_seleccionadas_callbacks,
)
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.boton_consultar import (
    boton_consultar_layout, boton_consultar_callbacks,
)
from modules.compras_k.componentes.dashboard_reporte.grid_reporte.grid_reporte import (
    grid_reporte_layout, grid_reporte_callbacks,
)
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.orquestador_reporte_k import (
    OrquestadorReporteK,
)
from modules.compras_k.componentes.dashboard_reporte.boton_exportar_reporte.boton_exportar_reporte import (
    boton_exportar_reporte_layout, boton_exportar_reporte_callbacks,
)
from modules.compras_k.componentes.dashboard_reporte.boton_exportar_reporte.orquestador_exportar_reporte_k import (
    OrquestadorExportarReporteK,
)
from modules.compras_k.componentes.dashboard_reporte.filtro_sectores.filtro_sectores import (
    filtro_sectores_layout, filtro_sectores_callbacks)
from modules.compras_k.componentes.dashboard_reporte.label_sectores_seleccionados.label_sectores_seleccionados import (
    label_sectores_seleccionados_layout, label_sectores_seleccionados_callbacks )





def dashboard_reporte_layout(prefijo=""):
    return html.Div([
        html.Div([
            filtro_fechas_layout(prefijo=prefijo),
            filtro_empresas_layout(prefijo=prefijo),
            filtro_sectores_layout(prefijo=prefijo),
            boton_consultar_layout(prefijo=prefijo),
            boton_exportar_reporte_layout(prefijo=prefijo),
        ], style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "alignItems": "flex-end"}),

        html.Div([
            label_empresas_seleccionadas_layout(prefijo=prefijo),
            label_sectores_seleccionados_layout(prefijo=prefijo),
        ], style={"marginTop": "10px", "marginBottom": "16px"}),
        grid_reporte_layout(prefijo=prefijo),
    ])


def dashboard_reporte_callbacks(app, prefijo="", etl=None):
    filtro_fechas_callbacks(app, prefijo=prefijo)
    filtro_empresas_callbacks(app, prefijo=prefijo)
    label_empresas_seleccionadas_callbacks(
        app, prefijo=prefijo, store_id=f"{prefijo}fe-store-empresas"
    )
    filtro_sectores_callbacks(app, prefijo=prefijo)
    label_sectores_seleccionados_callbacks(app, prefijo=prefijo, store_id=f"{prefijo}fs-store-sectores")
    
    
    boton_consultar_callbacks(
        app, prefijo=prefijo,
        orquestador=OrquestadorReporteK(),
    )
    grid_reporte_callbacks(app, prefijo=prefijo)
    
    boton_exportar_reporte_callbacks(
        app, prefijo=prefijo,
        orquestador=OrquestadorExportarReporteK(),
    )
    
    
    
    
    
    
    
    
    
    
    
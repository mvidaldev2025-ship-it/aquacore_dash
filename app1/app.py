# C:\Aquacore_Dash\app1\app.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dash
from dash import Dash, html, dcc, Input, Output
import dash_bootstrap_components as dbc

from database.auth import init_usuarios
from components.login_layout import login_layout, login_callbacks
from components.navbar import navbar_layout, navbar_callbacks
from components.sidebar import sidebar_layout, sidebar_callbacks

from modules.corridas.orquestador_etl_corrida import OrquestadorETLCorridas
from modules.corridas.orquestador_export_corridas import OrquestadorExportCorridas
from modules.llenado.orquestador_llenado import OrquestadorLlenado
from modules.gestion_datos.orquestador_guardar_db import OrquestadorGuardarDb
from modules.gestion_datos.orquestador_carga_semanal import OrquestadorCostos
from modules.control_costos.orquestador_consulta_costos import OrquestadorConsultaCostos
from modules.control_costos.orquestador_reporte_costos import OrquestadorReporteCostos
from modules.control_costos.orquestador_analisis_costos import OrquestadorAnalisisCostos
from modules.gestion_datos.orquestador_estandares import OrquestadorEstandares
from modules.graficas.orquestador_graficas import OrquestadorGraficas
from modules.cuentas_pagar.bot.logic.orquestador_empresas_bot import OrquestadorEmpresasBot
from modules.proyecciones.orquestador_proyecciones import OrquestadorProyecciones
from modules.gestion_datos.exportar_lote_liquidado.orquestador_export_lote_liq import OrquestadorExportLoteLiq
from modules.gestion_datos.guardar_lote_liquidado.orquestador_guardar_lote_liq import OrquestadorGuardarLoteLiq
from modules.compras_k.componentes.carga_datos.boton_cargar_excel_k.orquestador_carga_mov_k import OrquestadorCargaMovK
from modules.compras_k.componentes.carga_datos.boton_guardar_bd_k.orquestador_guardar_kardex import OrquestadorGuardarKardex
from modules.compras_k.componentes.carga_datos.boton_exportar_k.orquestador_export_kardex import OrquestadorExportKardex
from modules.compras_k.componentes.crud_reglas_categoria.boton_exportar_reglas_bd.orquestador_exportar_reglas_bd import OrquestadorExportarReglasBd
from modules.compras_k.componentes.carga_datos.boton_consultar_bd_k.orquestador_consultar_bd_k import OrquestadorConsultarBdK
from modules.compras_k.componentes.bot_kardex.components.panel_empresas.logic.etl_empresas import EtlEmpresasKardex
from modules.proyeccion_multiple.logica.orquestador_pm import OrquestadorPm
from modules.gestion_datos.orquestador_estandares_curva import OrquestadorEstandardesCurva
from modules.gestion_datos.orquestador_costo_ap import OrquestadorCostoAp
from modules.gestion_datos.orquestador_precio_balanceado import OrquestadorPrecioBalanceado
from modules.gestion_datos.orquestador_precios_camaron import OrquestadorPreciosCamaron
from modules.gestion_datos.parametros_proyeccion.pp_orquestador import PpOrquestador

from components.boton_cargar import boton_cargar_callbacks
from components.grid import grid_callbacks
from components.boton_exportar import boton_exportar_callbacks
from components.boton_cargar_doble import boton_cargar_doble_callbacks
from components.boton_guardar_db import boton_guardar_bd_callbacks
from components.filtros_cascada_3 import filtros_cascada_callbacks
from components.filtros_cascada_reporte import filtros_cascada_reporte_callbacks
from components.filtros_cascada_5 import filtros_cascada_5_callbacks
from components.crud_estandares import crud_estandares_callbacks
from components.crud_estandares_curva import crud_estandares_curva_callbacks
from components.crud_costo_ap import crud_costo_ap_callbacks
from components.crud_precio_balanceado import crud_precio_balanceado_callbacks
from components.crud_precios_camaron import crud_precios_camaron_callbacks
from components.filtros_graficas import filtros_graficas_callbacks
from components.panel_estandar import panel_estandar_callbacks
from components.widget_grafica import widget_grafica_callbacks, _calcular_costo_total_std
from components.panel_economico import panel_economico_callbacks
from components.boton_ejecutar_bot import boton_ejecutar_bot_callbacks
from components.proyecciones.filtros_proyecciones import filtros_proyecciones_callbacks
from components.proyecciones.tab_proyecciones import tab_proyecciones_callbacks
from components.proyecciones.widget_grafica_proyeccion import widget_grafica_proyeccion_callbacks
from components.proyecciones.panel_resumen_proy import panel_resumen_proy_callbacks
from components.proyecciones.panel_dias_proy import panel_dias_proy_callbacks
from components.proyecciones.panel_bio_proy import panel_bio_proy_callbacks
from components.proyecciones.panel_eco_proy import panel_eco_proy_callbacks
from components.proyecciones.tabla_proyeccion import tabla_proyeccion_callbacks
from components.proyecciones.panel_consola_proy import panel_consola_proy_callbacks
from components.boton_guardar_lote_liq import boton_guardar_lote_liq_callbacks
from components.switch_modo_lote_liq import switch_modo_lote_liq_callbacks
from components.parametros_proyeccion.pp_crud import pp_crud_callbacks
from modules.cuentas_pagar.bot.components.crud_empresas_bot import crud_empresas_bot_callbacks
from modules.cuentas_pagar.bot.components.panel_cxp_bot import panel_cxp_bot_callbacks
from modules.cuentas_pagar.bot.components.panel_cheques_bot import panel_cheques_bot_callbacks
from modules.cuentas_pagar.bot.components.panel_login_bot import panel_login_bot_callbacks
from modules.control_costos.planificador.planificador import planificador_callbacks
from modules.compras_k.componentes.crud_proveedores.crud_proveedores import crud_proveedores_callbacks
from modules.compras_k.componentes.crud_reglas_categoria.crud_reglas_categoria import crud_reglas_categoria_callbacks
from modules.compras_k.componentes.carga_datos.boton_cargar_excel_k.boton_cargar_excel_k import boton_cargar_excel_k_callbacks
from modules.compras_k.componentes.carga_datos.boton_guardar_bd_k.boton_guardar_bd_k import boton_guardar_bd_k_callbacks
from modules.compras_k.componentes.carga_datos.grid_k.grid_k import grid_k_callbacks
from modules.compras_k.componentes.carga_datos.boton_exportar_k.boton_exportar_k import boton_exportar_k_callbacks
from modules.compras_k.componentes.crud_reglas_categoria.boton_exportar_reglas_bd.boton_exportar_reglas_bd import boton_exportar_reglas_bd_callbacks
from modules.compras_k.componentes.carga_datos.boton_consultar_bd_k.boton_consultar_bd_k import boton_consultar_bd_k_callbacks
from modules.compras_k.componentes.dashboard_reporte.dashboard_reporte import dashboard_reporte_callbacks
from modules.compras_k.componentes.crud_reglas_sector.crud_reglas_sector import crud_reglas_sector_callbacks
from modules.compras_k.componentes.bot_kardex.components.panel_login.panel_login import panel_login_callbacks
from modules.compras_k.componentes.bot_kardex.components.panel_empresas.panel_empresas import panel_empresas_callbacks
from modules.compras_k.componentes.bot_kardex.components.panel_fechas.panel_fechas import panel_fechas_callbacks
from modules.compras_k.componentes.bot_kardex.components.panel_consola.panel_consola import panel_consola_callbacks
from modules.compras_k.componentes.bot_kardex.components.switch_modo_completo.switch_modo_completo import switch_modo_completo_callbacks
from modules.compras_k.componentes.bot_kardex.components.boton_ejecutar.boton_ejecutar_bot_kardex import boton_ejecutar_bot_kardex_callbacks
from modules.proyeccion_multiple.proyeccion_multiple import proyeccion_multiple_callbacks
from modules.control_costos.orquestador_export_costos import OrquestadorExportCostos

FONT_AWESOME = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"

# ── Inicializar usuarios ───────────────────────────────────────
init_usuarios()

# ── Crear app ─────────────────────────────────────────────────
app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, FONT_AWESOME],
    external_scripts=[
        "https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js",
        "https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js",
    ],
    use_pages=True,
    suppress_callback_exceptions=True,
)
app.title = "AquaCore"
server = app.server

# ── Orquestadores ─────────────────────────────────────────────
orquestador_etl_corridas      = OrquestadorETLCorridas()
orquestador_export_corridas   = OrquestadorExportCorridas()
orquestador_llenado           = OrquestadorLlenado()
orquestador_carga_semanal     = OrquestadorCostos()
orquestador_guardar_db        = OrquestadorGuardarDb()
orquestador_consulta_costos   = OrquestadorConsultaCostos()
orquestador_reporte_costos    = OrquestadorReporteCostos()
orquestador_estandares        = OrquestadorEstandares()
orquestador_analisis_costos   = OrquestadorAnalisisCostos()
orquestador_graficas          = OrquestadorGraficas()
orquestador_empresas_bot      = OrquestadorEmpresasBot()
orquestador_proyecciones      = OrquestadorProyecciones()
orquestador_export_lote_liq   = OrquestadorExportLoteLiq()
orquestador_guardar_lote_liq  = OrquestadorGuardarLoteLiq()
orquestador_carga_mov_k       = OrquestadorCargaMovK()
orquestador_guardar_kardex    = OrquestadorGuardarKardex()
orquestador_export_kardex     = OrquestadorExportKardex()
orquestador_exportar_reglas_bd = OrquestadorExportarReglasBd()
orquestador_consultar_bd_k    = OrquestadorConsultarBdK()
orquestador_empresas_kardex   = EtlEmpresasKardex()
orquestador_pm                = OrquestadorPm()
orquestador_export_costos     = OrquestadorExportCostos()

# ── Layout raíz con guard de sesión ───────────────────────────
app.layout = html.Div([
    html.Div("Versión Demo — AquaCore", style={"backgroundColor": "#c0392b", "color": "white", "textAlign": "center",
                                               "fontWeight": "bold", "fontSize": "14px",
                                               "height": "var(--demo-banner-h)", "lineHeight": "var(--demo-banner-h)",
                                               "boxSizing": "border-box", "padding": "0",
                                               "position": "fixed", "top": "0", "left": "0", "width": "100%", "zIndex": "9999"}),
    dcc.Store(id="session-store", storage_type="session"),
    html.Div(id="root-content"),
])


@app.callback(
    Output("root-content", "children"),
    Input("session-store", "data"),
)
def mostrar_contenido(session):
    if not session:
        return login_layout()
    return html.Div([
        navbar_layout(),
        sidebar_layout(),
        html.Div(
            dash.page_container,
            id="page-content",
            style={
                "marginTop": "calc(var(--navbar-height) + var(--demo-banner-h))",
                "marginLeft": "220px",
                "padding": "18px 20px",
                "paddingBottom": "38px",
                "transition": "margin-left 0.28s ease",
            }
        ),
        html.Footer(
            html.Span("Desarrollado por GenTech — AquaCore © 2025-2026"),
            className="aqua-footer",
        ),
    ])


# ── Callbacks ─────────────────────────────────────────────────
login_callbacks(app)
navbar_callbacks(app)
sidebar_callbacks(app)

# Corridas
boton_cargar_callbacks(app, prefijo="corridas-", orquestador=orquestador_etl_corridas)
grid_callbacks(app, prefijo="corridas-", store_entrada_id="corridas-store-resultado",
               store_editado_id="corridas-store-editado", store_selected_id="corridas-store-selected", fixed_first_n=4)
boton_exportar_callbacks(app, prefijo="corridas-", orquestador=orquestador_export_corridas,
                         store_editado_id="corridas-store-editado", store_selected_id="corridas-store-selected",
                         store_meta_id="corridas-store-meta")

# Llenado
boton_cargar_doble_callbacks(app, prefijo="llenado-", orquestador=orquestador_llenado)

# Gestion de Datos
boton_cargar_callbacks(app, prefijo="costos-", orquestador=orquestador_carga_semanal)
grid_callbacks(app, prefijo="costos-", store_entrada_id="costos-store-resultado",
               store_editado_id="costos-store-editado", store_selected_id="costos-store-selected", fixed_first_n=4)
boton_guardar_bd_callbacks(app, prefijo="costos-", orquestador=orquestador_guardar_db)

# Control de costos
filtros_cascada_callbacks(app, prefijo="control-", orquestador=orquestador_consulta_costos)
grid_callbacks(app, prefijo="control-", store_entrada_id="control-store-resultado",
               store_editado_id="control-store-editado", store_selected_id="control-store-selected", fixed_first_n=4)
filtros_cascada_reporte_callbacks(app, prefijo="reporte-", orquestador=orquestador_reporte_costos)
filtros_cascada_5_callbacks(app, prefijo="analisis-", orquestador=orquestador_analisis_costos)
planificador_callbacks(app, prefijo="sim-")
boton_exportar_callbacks(
    app,
    prefijo="control-",
    orquestador=orquestador_export_costos,
    store_editado_id="control-store-editado",
    store_selected_id="control-store-selected",
    store_meta_id="control-store-meta"
)

# Estandares y CRUDs
crud_estandares_callbacks(app, prefijo="gestion-", orquestador=orquestador_estandares)
crud_estandares_curva_callbacks(app, prefijo="gestion-", orquestador=OrquestadorEstandardesCurva())
crud_costo_ap_callbacks(app, prefijo="gestion-", orquestador=OrquestadorCostoAp())
crud_precios_camaron_callbacks(app, prefijo="gestion-", orquestador=OrquestadorPreciosCamaron())
crud_precio_balanceado_callbacks(app, prefijo="gestion-", orquestador=OrquestadorPrecioBalanceado())

# Seguimiento
filtros_graficas_callbacks(app, prefijo="seg-", orquestador=orquestador_graficas)
panel_estandar_callbacks(app, prefijo="seg-", trigger_id="seg-fg-trigger", orquestador=orquestador_graficas)
panel_economico_callbacks(app, prefijo="seg-", trigger_id="seg-fg-trigger", orquestador=orquestador_graficas)

widget_grafica_callbacks(app, prefijo="seg-fca-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"fca": "FCA"},
    fns_estandar={"Estándar": lambda est, dias: [est["fca"]] * len(dias) if est and "fca" in est else []},
    yrange=None, panel_store_id="seg-pe-store-ajustado")

widget_grafica_callbacks(app, prefijo="seg-gr-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"gramos": "GRAMOS PROMEDIO"},
    fns_estandar={"Estándar": lambda est, dias: [round(est["peso_inicial_gr"] + est["gr_dia"] * d, 2) for d in dias]
                  if est and "peso_inicial_gr" in est and "gr_dia" in est else []},
    yrange=None, panel_store_id="seg-pe-store-ajustado", desde_cero=True)

widget_grafica_callbacks(app, prefijo="seg-sob-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"sobrevivencia": "SOBREVIVENCIA (TRANSFERIDA)"},
    fns_estandar={"Estándar": lambda est, dias: [round(1 - est["mortalidad_dia"] * d, 4) for d in dias]
                  if est and "mortalidad_dia" in est else []},
    yrange=[0, 1.05], panel_store_id="seg-pe-store-ajustado")

widget_grafica_callbacks(app, prefijo="seg-cl-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"costo_libra": "COSTO LIBRA"},
    fns_estandar=None, fn_estandar_factory=None, yrange=None,
    panel_store_id="seg-pe-store-ajustado", panel_economico_store_id="seg-pe2-store-economico")

widget_grafica_callbacks(app, prefijo="seg-lbha-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"lb_ha_dia": "LIBRAS DE CAMARON X HECTAREA"},
    fns_estandar={"Estándar": lambda est, dias: [
        round(est["larvas_engorde_m2"] * 10000 * (1 - est["mortalidad_dia"] * d) *
              (est["peso_inicial_gr"] + est["gr_dia"] * d) / (454 * 1), 4) if d > 0 else None
        for d in dias] if est and "larvas_engorde_m2" in est else []},
    yrange=None, panel_store_id="seg-pe-store-ajustado")

widget_grafica_callbacks(app, prefijo="seg-ct-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"costo_total": "COSTO TOTAL", "venta_total": "venta_total"},
    fns_estandar=None, fn_estandar_factory=None, fn_recalcular=_calcular_costo_total_std,
    fn_datos=lambda trigger, eco: orquestador_graficas.obtener_datos_costo_venta(
        trigger["empresa"], trigger["sector"], trigger["corrida"], trigger["piscinas"],
        eco.get("tipo", "entero") if eco else "entero"),
    yrange=None, panel_store_id="seg-pe-store-ajustado", panel_economico_store_id="seg-pe2-store-economico")

# Graficas seguimiento - Animales por m2 y deltas
widget_grafica_callbacks(app, prefijo="seg-anim-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"animales_m2": "ANIMALES POR M2"},
    fns_estandar={"Estandar": lambda est, dias: [
        round(est["larvas_engorde_m2"] * (1 - est["mortalidad_dia"] * d), 4)
        if d > 0 else float(est.get("larvas_engorde_m2", 0))
        for d in dias] if est and "larvas_engorde_m2" in est else []},
    yrange=None, panel_store_id="seg-pe-store-ajustado", desde_cero=True)

widget_grafica_callbacks(app, prefijo="seg-dgr-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"delta_gr": "GRAMOS PROMEDIO"},
    fns_estandar={"Estandar": lambda est, dias: [round(est["gr_dia"] * 7, 4)] * len(dias)
                  if est and "gr_dia" in est else []},
    yrange=None, panel_store_id="seg-pe-store-ajustado")

def _obtener_delta_lb_ha(trigger, _eco):
    datos_raw = orquestador_graficas.obtener_datos_grafica(
        empresa=trigger["empresa"], sector=trigger["sector"],
        corrida=trigger["corrida"], piscinas=trigger["piscinas"],
        col_eje_x="EDAD (EN PISCINA)",
        cols_metricas={"_bio": "BIOMASA TOTAL (PESCA+PROYECTADA)"}
    )
    if not datos_raw:
        return None
    ha = orquestador_graficas.obtener_hectareas(
        trigger["empresa"], trigger["sector"], trigger["corrida"], trigger["piscinas"]
    )
    ha = float(ha) if ha and float(ha) > 0 else 1.0
    for pisc_data in datos_raw["piscinas"].values():
        bios = pisc_data.get("_bio", [])
        pisc_data["delta_lb_ha"] = [None] + [
            round((float(bios[i]) - float(bios[i-1])) / ha, 4)
            if bios[i] is not None and bios[i-1] is not None else None
            for i in range(1, len(bios))
        ]
    return datos_raw

widget_grafica_callbacks(app, prefijo="seg-dlb-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"delta_lb_ha": "delta_lb_ha"},
    fns_estandar=None, yrange=None, panel_store_id="seg-pe-store-ajustado",
    fn_datos=_obtener_delta_lb_ha)

def _obtener_delta_fca(trigger, _eco):
    datos_raw = orquestador_graficas.obtener_datos_grafica(
        empresa=trigger["empresa"], sector=trigger["sector"],
        corrida=trigger["corrida"], piscinas=trigger["piscinas"],
        col_eje_x="EDAD (EN PISCINA)",
        cols_metricas={"_bal": "LIBRAS BALANCEADO TOTAL", "_bio": "BIOMASA TOTAL (PESCA+PROYECTADA)"}
    )
    if not datos_raw:
        return None
    for pisc_data in datos_raw["piscinas"].values():
        bals = pisc_data.get("_bal", [])
        bios = pisc_data.get("_bio", [])
        delta_fca = [None]
        for i in range(1, len(bals)):
            try:
                d_bal = float(bals[i]) - float(bals[i-1]) if bals[i] is not None and bals[i-1] is not None else None
                d_bio = float(bios[i]) - float(bios[i-1]) if i < len(bios) and bios[i] is not None and bios[i-1] is not None else None
                if d_bal is not None and d_bio and d_bio > 0:
                    delta_fca.append(round(d_bal / d_bio, 4))
                else:
                    delta_fca.append(None)
            except Exception:
                delta_fca.append(None)
        pisc_data["delta_fca"] = delta_fca
    return datos_raw

widget_grafica_callbacks(app, prefijo="seg-dfca-", orquestador=orquestador_graficas, trigger_id="seg-fg-trigger",
    col_eje_x="EDAD (EN PISCINA)", cols_reales={"delta_fca": "delta_fca"},
    fns_estandar=None, yrange=None, panel_store_id="seg-pe-store-ajustado",
    fn_datos=_obtener_delta_fca)

# Bot CxP
crud_empresas_bot_callbacks(app, prefijo="gestion-eb-", orquestador=orquestador_empresas_bot)
panel_login_bot_callbacks(app)
panel_cxp_bot_callbacks(app, orquestador=orquestador_empresas_bot)
panel_cheques_bot_callbacks(app, orquestador=orquestador_empresas_bot)
boton_ejecutar_bot_callbacks(app)

# Proyecciones
filtros_proyecciones_callbacks(app, prefijo="cc-", orquestador=orquestador_proyecciones)
tab_proyecciones_callbacks(app, prefijo="cc-", orquestador=orquestador_proyecciones)
widget_grafica_proyeccion_callbacks(app, prefijo="cc-proy-cl-", store_id="cc-proy-store-reales",
    store_proy_id="cc-proy-store-proyeccion", col_x="dia",
    cols_y={"Costo libra": "costo_libra", "Precio libra": "precio_libra"})
widget_grafica_proyeccion_callbacks(app, prefijo="cc-proy-ct-", store_id="cc-proy-store-reales",
    store_proy_id="cc-proy-store-proyeccion", col_x="dia",
    cols_y={"Costo total": "costo_total", "Venta total": "venta_total"})
panel_resumen_proy_callbacks(app, prefijo="cc-")
panel_dias_proy_callbacks(app, prefijo="cc-")
panel_bio_proy_callbacks(app, prefijo="cc-")
panel_eco_proy_callbacks(app, prefijo="cc-", orquestador=orquestador_proyecciones)
tabla_proyeccion_callbacks(app, prefijo="cc-")
panel_consola_proy_callbacks(app, prefijo="cc-")

# Lotes liquidados
boton_exportar_callbacks(app, prefijo="costos-", orquestador=orquestador_export_lote_liq,
                         store_editado_id="costos-store-editado", store_selected_id="costos-store-selected",
                         store_meta_id="costos-store-meta")
boton_guardar_lote_liq_callbacks(app, orquestador=orquestador_guardar_lote_liq)
switch_modo_lote_liq_callbacks(app)

# Parametros proyecciones
pp_crud_callbacks(app, prefijo="gestion-pp-", orquestador=PpOrquestador())

# Kardex
crud_proveedores_callbacks(app, prefijo="kardex-")
crud_reglas_categoria_callbacks(app, prefijo="kardex-rc-")
crud_reglas_sector_callbacks(app, prefijo="kardex-rs-")
boton_cargar_excel_k_callbacks(app, prefijo="kardex-cd-", orquestador=orquestador_carga_mov_k)
boton_guardar_bd_k_callbacks(app, prefijo="kardex-cd-", orquestador=orquestador_guardar_kardex)
boton_exportar_k_callbacks(app, prefijo="kardex-cd-", orquestador=orquestador_export_kardex,
                           store_editado_id="kardex-cd-store-completo-k",
                           store_selected_id="kardex-cd-store-selected",
                           store_meta_id="kardex-cd-store-meta-k")
grid_k_callbacks(app, prefijo="kardex-cd-", store_entrada_id="kardex-cd-store-resultado-k",
                 store_editado_id=None, store_selected_id=None)
boton_exportar_reglas_bd_callbacks(app, prefijo="kardex-rc-", orquestador=orquestador_exportar_reglas_bd)
boton_consultar_bd_k_callbacks(app, prefijo="kardex-cd-", orquestador=orquestador_consultar_bd_k)
dashboard_reporte_callbacks(app, prefijo="kardex-dr-")

# Bot Kardex
panel_login_callbacks(app)
panel_empresas_callbacks(app, orquestador=orquestador_empresas_kardex)
switch_modo_completo_callbacks(app)
panel_fechas_callbacks(app)
panel_consola_callbacks(app)
boton_ejecutar_bot_kardex_callbacks(app)

# Proyecciones multiples
proyeccion_multiple_callbacks(app, prefijo="cc-", orquestador=orquestador_pm)
# modules/compras_k/componentes/dashboard_reporte/boton_consultar/test.py
from datetime import date
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.procesador_reporte_k import ProcesadorReporteK

procesador = ProcesadorReporteK()

fecha_desde = date(2026, 1, 1)
fecha_hasta = date(2026, 5, 1)
empresas = ["HENGXIN"]

df_polars = procesador.procesar(fecha_desde, fecha_hasta, empresas)

df_pandas = df_polars.to_pandas()
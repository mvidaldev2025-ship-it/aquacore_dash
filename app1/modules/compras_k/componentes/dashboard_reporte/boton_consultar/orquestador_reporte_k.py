# modules/compras_k/componentes/dashboard_reporte/boton_consultar/orquestador_reporte_k.py
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.etl_reporte_k import EtlReporteK
from modules.compras_k.componentes.dashboard_reporte.boton_consultar.procesador_reporte_k import ProcesadorReporteK


class OrquestadorReporteK:

    def __init__(self):
        self.etl = EtlReporteK()
        self.procesador = ProcesadorReporteK(etl=self.etl)

    def ejecutar(self, fecha_desde, fecha_hasta, empresas, sectores=None) -> dict:
        df = self.procesador.procesar(fecha_desde, fecha_hasta, empresas, sectores)
        periodos = [c for c in df.columns
                    if c not in ("categoria", "tipo_fila", "total_anual", "promedio_mensual")]
        return {
            "filas": df.to_dicts(),
            "periodos": periodos,
        }
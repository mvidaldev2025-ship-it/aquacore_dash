# modules/compras_k/componentes/dashboard_reporte/boton_exportar_reporte/orquestador_exportar_reporte_k.py
import os
from modules.compras_k.componentes.dashboard_reporte.boton_exportar_reporte.exportador_reporte_k import ExportadorReporteK, MODO_SERVIDOR
from modules.compras_k.componentes.dashboard_reporte.boton_exportar_reporte.procesador_disenio_reporte_k import ProcesadorDisenioReporteK


class OrquestadorExportarReporteK:

    def __init__(self):
        self.exportador = ExportadorReporteK()

    def ejecutar(self, resultado: dict, empresas: list[str],
             sectores: list[str], fecha_desde: str, fecha_hasta: str) -> dict | str:
        ruta = self.exportador.exportar(
            filas=resultado.get("filas", []),
            periodos=resultado.get("periodos", []),
            empresas=empresas or [],
            sectores=sectores or [],
            fecha_desde=fecha_desde,
            fecha_hasta=fecha_hasta,
        )
        ProcesadorDisenioReporteK(ruta=ruta).procesar()

        if MODO_SERVIDOR:
            with open(ruta, "rb") as f:
                bytes_archivo = f.read()
            os.remove(ruta)
            return {"bytes": bytes_archivo, "nombre": os.path.basename(ruta)}
        return ruta
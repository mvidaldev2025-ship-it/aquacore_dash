# modules/gestion_datos/exportar_lote_liquidado/procesador_disenio_lote_liq.py
from modules.gestion_datos.exportar_lote_liquidado.disenio_lote_liquidado import DisenioLoteLiquidado


class ProcesadorDisenioLoteLiq:

    def __init__(self, ruta):
        self.ruta = ruta

    def procesar(self):
        DisenioLoteLiquidado(self.ruta)\
            .cargar()\
            .ocultar_cuadricula()\
            .colorear_encabezado()\
            .bordes_encabezado()\
            .ajustar_ancho_columnas()\
            .guardar()
        return self
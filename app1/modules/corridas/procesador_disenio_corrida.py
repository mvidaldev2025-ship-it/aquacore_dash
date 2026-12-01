# modules/corridas/logic/procesador_disenio_corridas.py
from modules.corridas.disenio_corridas import DisenioExcelCorridas
from modules.corridas.diccionarios_corridas import (
    lista_a_excluir, color_diccionario, color_diccionario2, color_diccionario3,
    Lista_sangria, lista_negrita, lista_negrita2,
    lista_insertar_filas, lista_insertar_filas1
)

class ProcesadorDisenioCorridas:
    """
    Aplica el diseño completo al Excel exportado de corridas.
    """
    def __init__(self, ruta):
        self.ruta = ruta

    def procesar(self):
        disenio = DisenioExcelCorridas(self.ruta)
        disenio.cargar()\
            .ocultar_cuadricula()\
            .alinear_primera_columna()\
            .ajustar_ancho_columnas()\
            .colorear_encabezado()\
            .aplicar_bordes()\
            .aplicar_color_filas(lista_a_excluir, color_diccionario)\
            .aplicar_color_filas(lista_a_excluir, color_diccionario2)\
            .aplicar_color_filas(lista_a_excluir, color_diccionario3)\
            .aplicar_sangria(lista_a_excluir, Lista_sangria, switch=1)\
            .aplicar_negrita(hojas_excluir=['DATOS','MAESTRO'], lista_negrita=lista_negrita, switch=1)\
            .aplicar_negrita(hojas_excluir=['DATOS','MAESTRO'], lista_negrita=lista_negrita2, switch=0)\
            .insertar_filas(lista_a_excluir, lista_insertar_filas, insertar=1, max_filas_vacias=3)\
            .insertar_filas(lista_a_excluir, lista_insertar_filas1, insertar=5, max_filas_vacias=3)\
            .guardar()
        return self
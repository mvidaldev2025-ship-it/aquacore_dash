from core.cargador import CargadorArchivos
from modules.corridas.procesador_corridas import ProcesadorCorridas
from modules.corridas.procesador_reporte_corridas import ProcesadorReporteCorridas
from modules.corridas.exportador_corridas import ExportadorCorridas
from modules.corridas.disenio_corridas import DisenioExcelCorridas
from modules.corridas.diccionarios_corridas import (
                                                lista_a_excluir, color_diccionario,
                                                color_diccionario2,color_diccionario3,
                                                Lista_sangria,lista_negrita,
                                                lista_negrita2,color_diccionario4,
                                                lista_insertar_filas,lista_insertar_filas1
                                                )
cargador_corridas = CargadorArchivos(
    #ruta=r"e:\PROYECTOS PYTHON\0 PROYECTOS PY-PARA EXE\Galveilla_X1\bases\corridas",
    ruta=r"E:\PROYECTOS PYTHON\0 PROYECTOS PY-PARA EXE\bases\corridas",
    todas_las_hojas=True
)

datos_crudos_corridas = cargador_corridas.cargar()
procesador_corridas=ProcesadorCorridas(datos_crudos_corridas)


procesador_corridas.procesar()
datos_procesados_corridas=procesador_corridas.datos_procesados

#Sacando el df del dict
primer_archivo=list(datos_procesados_corridas.keys())[0]
primer_hoja = list(datos_procesados_corridas[primer_archivo].keys())[0]
df_para_reporte = datos_procesados_corridas[primer_archivo][primer_hoja]["df"]

procesador_reporte = ProcesadorReporteCorridas(df_para_reporte)
procesador_reporte.procesar()
df_dict = procesador_reporte.get_dict()
df_maestro = procesador_reporte.get_maestro()


exportador = ExportadorCorridas()
diccionario_export = {}
diccionario_export["DATOS"] = df_para_reporte      
diccionario_export["MAESTRO"] = df_maestro          
diccionario_export.update(df_dict)        
ruta = exportador.exportar(diccionario_export)

disenio = DisenioExcelCorridas(ruta)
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
    
    

#lista_sumas = [col.upper() for col in lista_sumas]



#print(lista_sumas)









# modules/compras_k/componentes/dashboard_reporte/boton_exportar_reporte/procesador_disenio_reporte_k.py
from modules.compras_k.componentes.dashboard_reporte.boton_exportar_reporte.disenio_reporte_k import DisenioReporteK



class ProcesadorDisenioReporteK:

    def __init__(self, ruta: str):
        self.ruta = ruta

    def procesar(self):
        lista_encabezado = ["Categoria"]
        lista_colores = ["CANTIDAD","OPERACION","INGRESOS","TOTAL INGRESOS",
                         "MATERIA PRIMA","TOTAL MATERIA PRIMA","OTRAS COMPRAS",
                         "TOTAL OTRAS COMPRAS","SUELDOS, SALARIOS Y BENEFICIOS",
                         "TOTAL SUELDOS, SALARIOS Y BENEFICIOS","TOTAL COMPRAS OPERACION",
                         "RESULTADO OPERACION","GASTOS FINANCIEROS","TOTAL GASTOS FINANCIEROS",
                         "RESULTADO OPERACION - FINANCIERO","INVERSIONES","TOTAL INVERSIONES",
                         "RESULTADO FINAL","OTRAS COMPRAS A RECLASIFICAR","TOTAL OTRAS COMPRAS A RECLASIFICAR",
                         "OTRAS COMPRAS A RECLASIFICAR","TOTAL OTRAS COMPRAS A RECLASIFICAR"]
        lista_negrita=["OPERACION"]
        lista_sangria = ["Categoria","OPERACION","CANTIDAD","OPERACION","INGRESOS","TOTAL INGRESOS",
                         "MATERIA PRIMA","TOTAL MATERIA PRIMA","OTRAS COMPRAS",
                         "TOTAL OTRAS COMPRAS","SUELDOS, SALARIOS Y BENEFICIOS",
                         "TOTAL SUELDOS, SALARIOS Y BENEFICIOS","TOTAL COMPRAS OPERACION",
                         "RESULTADO OPERACION","GASTOS FINANCIEROS","TOTAL GASTOS FINANCIEROS",
                         "RESULTADO OPERACION - FINANCIERO","INVERSIONES","TOTAL INVERSIONES",
                         "RESULTADO FINAL","OTRAS COMPRAS A RECLASIFICAR","TOTAL OTRAS COMPRAS A RECLASIFICAR",
                         "OTRAS COMPRAS A RECLASIFICAR","TOTAL OTRAS COMPRAS A RECLASIFICAR"]
        lista_valores_top=["TOTAL INGRESOS","TOTAL MATERIA PRIMA","TOTAL OTRAS COMPRAS",
                           "TOTAL SUELDOS, SALARIOS Y BENEFICIOS","TOTAL GASTOS FINANCIEROS",
                           "TOTAL INVERSIONES","TOTAL OTRAS COMPRAS A RECLASIFICAR"]
        lista_valores_bottom=["CANTIDAD","INGRESOS","MATERIA PRIMA","OTRAS COMPRAS",
                             "SUELDOS, SALARIOS Y BENEFICIOS","GASTOS FINANCIEROS",
                             "INVERSIONES","OTRAS COMPRAS A RECLASIFICAR"]
        lista_suma_horizontal=["Categoria","CANTIDAD","OPERACION","INGRESOS","MATERIA PRIMA",
                               "OTRAS COMPRAS","SUELDOS, SALARIOS Y BENEFICIOS",
                               "GASTOS FINANCIEROS","INVERSIONES","OTRAS COMPRAS A RECLASIFICAR"]
        
        d = DisenioReporteK(self.ruta)
        d.cargar()
        d.ocultar_cuadricula()
        col_fin = d.detectar_rango()
        d.colorear_fondo(lista_encabezado, "000000", col_desde=1, col_hasta=col_fin)
        d.colorear_fondo(lista_colores, "FDE9D9", col_desde=1, col_hasta=col_fin)
        d.colorear_letra(lista_encabezado,"FFFFFF",col_desde=1, col_hasta=col_fin)
        d.aplicar_negrita(lista_negrita,col_desde=1,col_hasta=col_fin)
        d.aplicar_sangria(lista_sangria,modo="excluir",col_aplicar=1,col_busqueda=1,nivel=2,max_filas_vacias=4)
        d.aplicar_borde(lista_valores_top,modo="top",col_desde=1,col_hasta=col_fin,col_busqueda=1,max_filas_vacias=4)
        d.aplicar_borde(lista_valores_bottom,modo="bottom",col_desde=1,col_hasta=col_fin,col_busqueda=1,max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="INGRESOS", nombre_fin="TOTAL INGRESOS",
                      nombre_resultado="TOTAL INGRESOS" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="MATERIA PRIMA", nombre_fin="TOTAL MATERIA PRIMA",
                      nombre_resultado="TOTAL MATERIA PRIMA" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="OTRAS COMPRAS", nombre_fin="TOTAL OTRAS COMPRAS",
                      nombre_resultado="TOTAL OTRAS COMPRAS" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="SUELDOS, SALARIOS Y BENEFICIOS", nombre_fin="TOTAL SUELDOS, SALARIOS Y BENEFICIOS",
                      nombre_resultado="TOTAL SUELDOS, SALARIOS Y BENEFICIOS" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="GASTOS FINANCIEROS", nombre_fin="TOTAL GASTOS FINANCIEROS",
                      nombre_resultado="TOTAL GASTOS FINANCIEROS" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="INVERSIONES", nombre_fin="TOTAL INVERSIONES",
                      nombre_resultado="TOTAL INVERSIONES" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        d.suma_vertical(nombre_inicio="OTRAS COMPRAS A RECLASIFICAR", nombre_fin="TOTAL OTRAS COMPRAS A RECLASIFICAR",
                      nombre_resultado="TOTAL OTRAS COMPRAS A RECLASIFICAR" ,col_desde=2,col_hasta=col_fin-2,
                      col_busqueda=1, max_filas_vacias=4)
        # Filas calculadas — fórmulas algebraicas
        d.formula_calculada(
            nombre_fila="TOTAL COMPRAS OPERACION",
            nombres_sumandos=["TOTAL MATERIA PRIMA", "TOTAL OTRAS COMPRAS",
                              "TOTAL SUELDOS, SALARIOS Y BENEFICIOS"],
            col_desde=2, col_hasta=col_fin-2, col_busqueda=1, max_filas_vacias=4
        )
        d.formula_calculada(
            nombre_fila="RESULTADO OPERACION",
            nombres_sumandos=["TOTAL INGRESOS", "TOTAL COMPRAS OPERACION"],
            col_desde=2, col_hasta=col_fin-2, col_busqueda=1, max_filas_vacias=4
        )
        d.formula_calculada(
            nombre_fila="RESULTADO OPERACION - FINANCIERO",
            nombres_sumandos=["RESULTADO OPERACION", "TOTAL GASTOS FINANCIEROS"],
            col_desde=2, col_hasta=col_fin-2, col_busqueda=1, max_filas_vacias=4
        )
        d.formula_calculada(
            nombre_fila="RESULTADO FINAL",
            nombres_sumandos=["RESULTADO OPERACION - FINANCIERO", "TOTAL INVERSIONES"],
            col_desde=2, col_hasta=col_fin-2, col_busqueda=1, max_filas_vacias=4
        )
        
        
        
        
        d.suma_horizontal(lista_suma_horizontal,modo="excluir",col_desde=2, col_hasta=col_fin-2,
                          col_resultado=col_fin-1,col_busqueda=1, max_filas_vacias=4)
        d.promedio_horizontal(lista_suma_horizontal,modo="excluir",col_desde=2, col_hasta=col_fin-2,
                          col_resultado=col_fin,col_busqueda=1, max_filas_vacias=4)
        d.guardar()
        

        
       
        


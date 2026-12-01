dict_cambio_name_col={
     'GRAMOS': 'GRAMOS-PLANTA',
     'TAMANO PROMEDIO': 'GRAMOS PROMEDIO',
     'EDAD': 'EDAD (EN LOTE)',
     'LARVAS': 'LARVAS (INICIAL LOTE)',
     'SOBREVIVENCIA': 'SOBREVIVENCIA (TRANSFERIDA)',
     'BALANCEADO': 'LIBRAS BALANCEADO',
     'COSTO LB': 'COSTO LIBRA',         
    }

column_order = [
'EMPRESA', 'CENTRO DE PRODUCCION', 'CENTRO DE COSTO', 'CORRIDA', 'FECHA PESCA',
'AGUAJE', 'OBSERVACIONES', 'CORRIDA ORIGEN', 'FECHA DESDE', 'FECHA SIEMBRA',
'FECHA CORTE', 'HECTAREAJE', 'EDAD (EN LOTE)', 'EDAD (EN PISCINA)', 'DIAS SECOS',
'LARVAS (INICIAL LOTE)', 'LARVAS (TRANSFERIDAS)', 'LARVAS (ACTUALES)',
'SOBREVIVENCIA (LOTE)|LV COSECHA', 'SOBREVIVENCIA (TRANSFERIDA)', 'DENSIDAD',
'PESO INICIAL', 'LABORATORIO', 'NAUPLIO','CODIGO LARVA' ,'GRAMOS-PLANTA', 'GRAMOS PROMEDIO',
'PESO IDEAL', 'CRECIMIENTO DIA', 'ANIMALES POR M2',
'LIBRAS REMITIDAS', 'LBS. PESO PLANTA', 'BIOMASA PROYECTADA',
'BIOMASA TOTAL (PESCA+PROYECTADA)', 'LIBRAS DE CAMARON X HECTAREA',
'LIBRAS BALANCEADO', 'BALANCEADO TRANSFERIDO', 'LIBRAS BALANCEADO TOTAL',
'FCA', 'VENTA PESCA', 'VENTA RALEO', 'VENTA PROYECTADA',
'TOTAL VENTA (PESCA+PROYECTADA)',

'LARVA', 'COSTO BALANCEADO', 'MANO OBRA', 'INSUMOS', 'COSTO DIRECTO',
'COMBUSTIBLE', 'MANT. Y REPARACIONES', 'SUMINISTRO Y MATERIALES',
'OTROS COSTOS INDIRECTOS', 'SERVICIOS', 'SUELDO ADM', 'ENERGIA ELECTRICA',
'GASTOS NO DEDUCIBLES', 'OTROS GASTOS', 'OTROS GTS. ADMINISTRATIVOS',
'OTROS', 'INTERESES BANCARIOS', 'DEPRECIACIONES', 'ARRIENDO',
'COSTO INDIRECTO',

'COSTO DIRECTO COSTO TRANSFERENCIA',
'COSTO INDIRECTO COSTO TRANSFERENCIA',
'COSTO TRANSFERENCIA', 'COSTO TOTAL', 'RESULTADO ESPERADO',
'PRECIO ESPERADO', 'COSTO LIBRA DIRECTO', 'COSTO LIBRA',
'MARGEN ESPERADO', 'COSTO BALANCEADO (LB)',
]


lista_sumas=['HECTAREAJE', 'LARVAS (TRANSFERIDAS)', 'LARVAS (ACTUALES)', 
             'LIBRAS REMITIDAS', 'LBS. PESO PLANTA', 'BIOMASA PROYECTADA', 
             'BIOMASA TOTAL (PESCA+PROYECTADA)', 'LIBRAS BALANCEADO', 
             'BALANCEADO TRANSFERIDO', 'LIBRAS BALANCEADO TOTAL', 
             'VENTA PESCA', 'VENTA RALEO', 'VENTA PROYECTADA',
             'TOTAL VENTA (PESCA+PROYECTADA)', 'LARVA', 'COSTO BALANCEADO', 
             'MANO OBRA', 'INSUMOS', 'COSTO DIRECTO', 'COMBUSTIBLE', 
             'MANT. Y REPARACIONES', 'SUMINISTRO Y MATERIALES', 
             'OTROS COSTOS INDIRECTOS', 'SERVICIOS', 'SUELDO ADM',
             'ENERGIA ELECTRICA', 'GASTOS NO DEDUCIBLES', 'OTROS GASTOS', 
             'OTROS GTS. ADMINISTRATIVOS', 'OTROS', 'INTERESES BANCARIOS',
             'DEPRECIACIONES', 'ARRIENDO', 'COSTO INDIRECTO', 
             'COSTO DIRECTO COSTO TRANSFERENCIA',
             'COSTO INDIRECTO COSTO TRANSFERENCIA', 'COSTO TRANSFERENCIA', 
             'COSTO TOTAL']

#---------------------------------------------------------
#-Lista de colores en el disenio
lista_a_excluir=['DATOS','MAESTRO']
color_diccionario = {
    'EDAD (EN PISCINA)': '00FCE4D6',
    'DENSIDAD': '00FCE4D6',
    'CRECIMIENTO DIA': '00FCE4D6',
    'BIOMASA TOTAL (PESCA+PROYECTADA)': '00FCE4D6',
    'LIBRAS DE CAMARON X HECTAREA': '00FCE4D6',
    'LIBRAS BALANCEADO TOTAL': '00FCE4D6',
    'COSTO DIRECTO': '00FCE4D6',
    'COSTO INDIRECTO': '00FCE4D6',
    'COSTO TRANSFERENCIA': '00FCE4D6',
    'COSTO TOTAL': '00FCE4D6',
    'RESULTADO ESPERADO': '00FCE4D6',
}


color_diccionario1={
    'Costo_AP': '00DAEEF3',
    'Centro de costo_': '00DAEEF3'
    }

color_diccionario2={
    'EMPRESA': '00FFF2CC',
    'TOTAL VENTA (PESCA+PROYECTADA)':'00FFF2CC'
    
    }
color_diccionario3={
    'OTROS COSTOS INDIRECTOS':'00FFFFFF',
    'FCA':'00FFFFFF'
    }




Lista_sangria=[
    'LIBRAS REMITIDAS', 'LBS. PESO PLANTA', 'BIOMASA PROYECTADA',
    'LIBRAS BALANCEADO', 'BALANCEADO TRANSFERIDO', 'VENTA PESCA', 
    'VENTA RALEO', 'VENTA PROYECTADA', 'LARVA', 'COSTO BALANCEADO', 
    'MANO OBRA', 'INSUMOS', 'COMBUSTIBLE', 'MANT. Y REPARACIONES', 
    'SUMINISTRO Y MATERIALES', 'OTROS COSTOS INDIRECTOS', 'SERVICIOS', 
    'SUELDO ADM', 'ENERGIA ELECTRICA', 'GASTOS NO DEDUCIBLES', 
    'OTROS GASTOS', 'OTROS GTS. ADMINISTRATIVOS', 'OTROS', 
    'INTERESES BANCARIOS', 'DEPRECIACIONES', 'ARRIENDO', 
    'COSTO DIRECTO COSTO TRANSFERENCIA', 'COSTO INDIRECTO COSTO TRANSFERENCIA', 
    
 
    ]


lista_negrita=[
    'CENTRO DE PRODUCCION', 'CENTRO DE COSTO', 'CORRIDA', 'FECHA PESCA',
    'AGUAJE', 'OBSERVACIONES', 'CORRIDA ORIGEN', 'FECHA DESDE', 'FECHA SIEMBRA',
    'FECHA CORTE', 'HECTAREAJE', 'EDAD (EN LOTE)', 'DIAS SECOS',
    'LARVAS (INICIAL LOTE)', 'LARVAS (TRANSFERIDAS)', 'LARVAS (ACTUALES)',
    'SOBREVIVENCIA (LOTE)|LV COSECHA', 'SOBREVIVENCIA (TRANSFERIDA)',
    'PESO INICIAL', 'LABORATORIO', 'NAUPLIO','CODIGO LARVA' ,'GRAMOS-PLANTA', 
    'GRAMOS PROMEDIO', 'PESO IDEAL', 'ANIMALES POR M2'
]



color_diccionario4={
    'costo_Mano Obra_HD': '00FFFF00',
    'costo_Insumos_HD':'00FFFF00',
    'costo_Costo indirecto_HD':'00FFFF00',
    'costo_Costo directo_HD':'00E6B8B7',
    'costo_Otros costos Indirectos_HD':'00E6B8B7',
    'costo_Costo transferencia_HD':'00E6B8B7',
    'costo_Costo total_HD':'00E6B8B7'
    }

lista_insertar_filas=[
    'TOTAL VENTA (PESCA+PROYECTADA)', 'COSTO TOTAL', 'RESULTADO ESPERADO'
    ]


lista_insertar_filas1=[
    'COSTO BALANCEADO (LB)'
    ]

lista_negrita2=[
    'costo_Costo directo_HD',
    'costo_Otros costos Indirectos_HD',
    'costo_Costo indirecto_HD',
    'costo_Costo transferencia_HD',
    'costo_Costo total_HD'
    ]

lista_insertar_filas1 = [col.upper() for col in lista_insertar_filas1]



print(lista_insertar_filas1)


#------------------
mapa_nombres_estandares = {
    "EDAD (EN PISCINA)": "DIAS ENGORDE",
    "FCA": "FCA",
    "CRECIMIENTO DIA": "GR DIA",
    "SOBREVIVENCIA (TRANSFERIDA)": "SOBREVIVENCIA ENGORDE",
    "MORTALIDAD DIARIA": "MORTALIDAD DIA",
    "COSTO LIBRA DIRECTO": "COSTO LIBRA DIRECTO",
    "COSTO LIBRA": "COSTO LIBRA",
}


#-------------------------------
# En diccionarios_costos.py agrega esto:

estructura_proporcion = [
    {"item": "Larva",                           "col": "LARVA",                                     "tipo": "detalle"},
    {"item": "Costo Balanceado",                "col": "COSTO BALANCEADO",                          "tipo": "detalle"},
    {"item": "Mano Obra",                       "col": "MANO OBRA",                                 "tipo": "detalle"},
    {"item": "Insumos",                         "col": "INSUMOS",                                   "tipo": "detalle"},
    {"item": "Costo Directo",                   "col": "COSTO DIRECTO",                             "tipo": "subtotal"},
    {"item": "Combustible",                     "col": "COMBUSTIBLE",                               "tipo": "detalle"},
    {"item": "Mant. y Reparaciones",            "col": "MANT. Y REPARACIONES",                      "tipo": "detalle"},
    {"item": "Suministro y Materiales",         "col": "SUMINISTRO Y MATERIALES",                   "tipo": "detalle"},
    {"item": "Otros Costos Indirectos",         "col": "OTROS COSTOS INDIRECTOS",                   "tipo": "subtotal"},
    {"item": "Servicios",                       "col": "SERVICIOS",                                 "tipo": "detalle"},
    {"item": "Sueldo ADM",                      "col": "SUELDO ADM",                                "tipo": "detalle"},
    {"item": "Energia Electrica",               "col": "ENERGIA ELECTRICA",                         "tipo": "detalle"},
    {"item": "Gastos no Deducibles",            "col": "GASTOS NO DEDUCIBLES",                      "tipo": "detalle"},
    {"item": "Otros Gastos",                    "col": "OTROS GASTOS",                              "tipo": "detalle"},
    {"item": "Otros Gts. Administrativos",      "col": "OTROS GTS. ADMINISTRATIVOS",                "tipo": "detalle"},
    {"item": "Otros",                           "col": "OTROS",                                     "tipo": "detalle"},
    {"item": "Intereses Bancarios",             "col": "INTERESES BANCARIOS",                       "tipo": "detalle"},
    {"item": "Depreciaciones",                  "col": "DEPRECIACIONES",                            "tipo": "detalle"},
    {"item": "Arriendo",                        "col": "ARRIENDO",                                  "tipo": "detalle"},
    {"item": "Costo Indirecto",                 "col": "COSTO INDIRECTO",                           "tipo": "subtotal"},
    {"item": "Costo Directo Transferencia",     "col": "COSTO DIRECTO COSTO TRANSFERENCIA",         "tipo": "detalle"},
    {"item": "Costo Indirecto Transferencia",   "col": "COSTO INDIRECTO COSTO TRANSFERENCIA",       "tipo": "detalle"},
    {"item": "Costo Transferencia",             "col": "COSTO TRANSFERENCIA",                       "tipo": "subtotal"},
    {"item": "Costo Total",                     "col": "COSTO TOTAL",                               "tipo": "total"},
]









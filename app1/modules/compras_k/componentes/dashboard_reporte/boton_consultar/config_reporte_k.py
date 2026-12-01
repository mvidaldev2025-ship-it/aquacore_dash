# modules/compras_k/componentes/dashboard_reporte/boton_consultar/config_reporte_k.py

GRUPO_SIN_CLASIFICAR = "SIN CLASIFICAR"

OPERACIONES_A_REALIZAR = {
    "TOTAL COMPRAS OPERACION": [
        {"nombre": "TOTAL MATERIA PRIMA", "operador": "+"},
        {"nombre": "TOTAL OTRAS COMPRAS", "operador": "+"},
        {"nombre": "TOTAL SUELDOS, SALARIOS Y BENEFICIOS", "operador": "+"},
    ],
    "RESULTADO OPERACION": [
        {"nombre": "TOTAL INGRESOS", "operador": "+"},
        {"nombre": "TOTAL COMPRAS OPERACION", "operador": "+"},
    ],
    "RESULTADO OPERACION - FINANCIERO": [
        {"nombre": "RESULTADO OPERACION", "operador": "+"},
        {"nombre": "TOTAL GASTOS FINANCIEROS", "operador": "+"},
    ],
    "RESULTADO FINAL": [
        {"nombre": "RESULTADO OPERACION - FINANCIERO", "operador": "+"},
        {"nombre": "TOTAL INVERSIONES", "operador": "+"},
    ],
}

FILAS_CANTIDAD = [
    "LIBRAS CAMARON",
    "MILLARES DE NAUPLIOS",
    "MILLARES DE LARVAS",
]


PLANTILLA_REPORTE = [
    {"tipo": "grupo_cantidad", "nombre": "CANTIDAD"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "separador", "nombre": "OPERACION"},
    {"tipo": "grupo", "categoria_reporte": "INGRESOS"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "grupo", "categoria_reporte": "MATERIA PRIMA"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "grupo", "categoria_reporte": "OTRAS COMPRAS"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "grupo", "categoria_reporte": "SUELDOS, SALARIOS Y BENEFICIOS"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "calculada", "nombre": "TOTAL COMPRAS OPERACION"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "calculada", "nombre": "RESULTADO OPERACION"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "grupo", "categoria_reporte": "GASTOS FINANCIEROS"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "calculada", "nombre": "RESULTADO OPERACION - FINANCIERO"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "grupo", "categoria_reporte": "INVERSIONES"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "calculada", "nombre": "RESULTADO FINAL"},
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "separador", "nombre": ""}, #----
    {"tipo": "grupo", "categoria_reporte": "OTRAS COMPRAS A RECLASIFICAR"},
    {"tipo": "grupo", "categoria_reporte": GRUPO_SIN_CLASIFICAR, "opcional": True},
]
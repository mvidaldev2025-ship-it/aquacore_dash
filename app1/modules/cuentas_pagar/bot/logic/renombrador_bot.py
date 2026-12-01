# modules/finanzas/cuentas_pagar/bot/renombrador_bot.py
import os
import glob
import openpyxl

CARPETA_CXP     = r"C:\Galveira_Downloads\finanzas\cxp"
CARPETA_CHEQUES = r"C:\Galveira_Downloads\finanzas\cheques"


def renombrar_descarga(carpeta: str, empresa: str, fecha_hasta: str, archivos_antes: set) -> str:
    """Renombra el archivo descargado con nombre empresa_fecha"""
    nombre_final = f"{empresa}_{fecha_hasta}.xlsx"
    destino = os.path.join(carpeta, nombre_final)

    # Si ya existe agregar sufijo
    if os.path.exists(destino):
        contador = 1
        while os.path.exists(destino):
            nombre_final = f"{empresa}_{fecha_hasta}_{contador}.xlsx"
            destino = os.path.join(carpeta, nombre_final)
            contador += 1

    # Buscar archivo nuevo
    archivos_ahora = set(glob.glob(os.path.join(carpeta, "*.xlsx")))
    nuevos = archivos_ahora - archivos_antes
    if nuevos:
        archivo = max(nuevos, key=os.path.getmtime)
        os.rename(archivo, destino)
        return destino

    # Si no hay nuevos buscar el más reciente con prefijo listado
    todos = glob.glob(os.path.join(carpeta, "listado*.xlsx"))
    if todos:
        archivo = max(todos, key=os.path.getmtime)
        os.rename(archivo, destino)
        return destino

    return None


def crear_vacio(carpeta: str, empresa: str, fecha_hasta: str) -> str:
    """Crea xlsx vacío con prefijo libro_ cuando no hay datos"""
    nombre = f"libro_{empresa}_{fecha_hasta}.xlsx"
    ruta = os.path.join(carpeta, nombre)
    wb = openpyxl.Workbook()
    wb.save(ruta)
    return ruta


def eliminar_vacios(carpeta: str):
    """Elimina todos los archivos libro_ de la carpeta"""
    for f in glob.glob(os.path.join(carpeta, "libro_*.xlsx")):
        os.remove(f)
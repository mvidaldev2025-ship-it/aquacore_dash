# modules/compras_k/componentes/bot_kardex/logic/renombrador_bot_kardex.py
import os
import glob
import openpyxl

CARPETA_KARDEX = r"C:\Galveira_Downloads\compras\kardex"


def renombrar_descarga_kardex(carpeta: str, empresa: str, fecha: str, archivos_antes: set) -> str:
    nombre_final = f"{empresa}_{fecha}_kardex.xlsx"
    destino = os.path.join(carpeta, nombre_final)

    if os.path.exists(destino):
        contador = 1
        while os.path.exists(destino):
            nombre_final = f"{empresa}_{fecha}_kardex_{contador}.xlsx"
            destino = os.path.join(carpeta, nombre_final)
            contador += 1

    archivos_ahora = set(glob.glob(os.path.join(carpeta, "*.xlsx")))
    nuevos = archivos_ahora - archivos_antes
    if nuevos:
        archivo = max(nuevos, key=os.path.getmtime)
        os.rename(archivo, destino)
        return destino

    todos = glob.glob(os.path.join(carpeta, "kardex*.xlsx"))
    if todos:
        archivo = max(todos, key=os.path.getmtime)
        os.rename(archivo, destino)
        return destino

    return None


def crear_vacio_kardex(carpeta: str, empresa: str, fecha: str) -> str:
    nombre = f"libro_{empresa}_{fecha}_kardex.xlsx"
    ruta = os.path.join(carpeta, nombre)
    wb = openpyxl.Workbook()
    wb.save(ruta)
    return ruta


def eliminar_vacios_kardex(carpeta: str):
    for f in glob.glob(os.path.join(carpeta, "libro_*.xlsx")):
        os.remove(f)
# modules/compras_k/componentes/carga_datos/boton_guardar_bd_k/orquestador_guardar_kardex.py
import re
import pandas as pd
from database.db import get_session
from database.models_tablas import compras_kardex
from sqlalchemy import delete


def _normalizar_columna(c: str) -> str:
    c = c.lower()
    c = re.sub(r"[ ./\-|]+", "_", c)  # cualquier racha de espacio/punto/slash/guion/pipe -> un solo "_"
    return c.strip("_")


class OrquestadorGuardarKardex:

    def guardar(self, records: list) -> str:
        df = pd.DataFrame(records)
        df = df.drop(columns=["__row_id", "__select__"], errors="ignore")
        df.columns = [_normalizar_columna(c) for c in df.columns]

        RENOMBRES = {
            "unidad_de_medida": "unidad_medida",
        }
        df = df.rename(columns=RENOMBRES)

        if df.empty or "empresa" not in df.columns or "fecha" not in df.columns:
            return "No hay datos validos para guardar (falta empresa o fecha)."

        columnas_tabla = set(compras_kardex.columns.keys())
        columnas_sobran = set(df.columns) - columnas_tabla
        if columnas_sobran:
            df = df.drop(columns=list(columnas_sobran))

        empresas = df["empresa"].dropna().unique().tolist()
        fecha_min = df["fecha"].min()
        fecha_max = df["fecha"].max()

        with get_session() as session:
            session.execute(
                delete(compras_kardex).where(
                    compras_kardex.c.empresa.in_(empresas),
                    compras_kardex.c.fecha >= fecha_min,
                    compras_kardex.c.fecha <= fecha_max,
                )
            )
            session.execute(
                compras_kardex.insert(),
                df.to_dict("records")
            )
            session.commit()

        msg = (f"{len(df)} registros guardados para "
               f"{', '.join(empresas)} ({fecha_min} a {fecha_max}).")
        if columnas_sobran:
            msg += f" | Columnas ignoradas (no estan en la tabla): {', '.join(sorted(columnas_sobran))}"
        return msg
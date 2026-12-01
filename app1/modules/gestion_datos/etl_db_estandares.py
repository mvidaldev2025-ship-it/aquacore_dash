# modules/gestion_datos/etl_db_estandares.py
import pandas as pd
from sqlalchemy import text
from database.db import get_session
from database.models_tablas import estandares


class EtlDbEstandares:

    def obtener_todos(self, empresa=None, sector=None):
        """
        Devuelve todos los estandares filtrados por empresa y sector.
        """
        session = get_session()
        try:
            if empresa and sector:
                resultado = session.execute(
                    text('''SELECT * FROM estandares
                            WHERE empresa = :empresa
                            AND sector = :sector
                            ORDER BY item'''),
                    {"empresa": empresa, "sector": sector}
                ).fetchall()
            elif empresa:
                resultado = session.execute(
                    text('''SELECT * FROM estandares
                            WHERE empresa = :empresa
                            ORDER BY sector, item'''),
                    {"empresa": empresa}
                ).fetchall()
            else:
                resultado = session.execute(
                    text('SELECT * FROM estandares ORDER BY empresa, sector, item')
                ).fetchall()
            if resultado:
                cols = ["id", "empresa", "sector", "item",
                        "direccion", "valor", "fecha_vigencia", "fecha_ingreso"]
                return pd.DataFrame(resultado, columns=cols)
            return pd.DataFrame()
        finally:
            session.close()

    def insertar(self, empresa, sector, item, direccion, valor, fecha_vigencia):
        """
        Inserta un nuevo estandar.
        """
        session = get_session()
        try:
            session.execute(
                text('''INSERT INTO estandares 
                        (empresa, sector, item, direccion, valor, fecha_vigencia)
                        VALUES (:empresa, :sector, :item, :direccion, :valor, :fecha_vigencia)'''),
                {"empresa": empresa, "sector": sector, "item": item,
                 "direccion": direccion, "valor": valor, "fecha_vigencia": fecha_vigencia}
            )
            session.commit()
        finally:
            session.close()

    def actualizar(self, id_registro, empresa, sector, item, direccion, valor, fecha_vigencia):
        """
        Actualiza un estandar existente por id.
        """
        session = get_session()
        try:
            session.execute(
                text('''UPDATE estandares
                        SET empresa = :empresa, sector = :sector, item = :item,
                            direccion = :direccion, valor = :valor,
                            fecha_vigencia = :fecha_vigencia
                        WHERE id = :id'''),
                {"empresa": empresa, "sector": sector, "item": item,
                 "direccion": direccion, "valor": valor,
                 "fecha_vigencia": fecha_vigencia, "id": id_registro}
            )
            session.commit()
        finally:
            session.close()

    def eliminar(self, id_registro):
        """
        Elimina un estandar por id.
        """
        session = get_session()
        try:
            session.execute(
                text('DELETE FROM estandares WHERE id = :id'),
                {"id": id_registro}
            )
            session.commit()
        finally:
            session.close()

    def obtener_empresas(self):
        session = get_session()
        try:
            resultado = session.execute(
                text('SELECT DISTINCT empresa FROM estandares ORDER BY empresa')
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_sectores(self, empresa):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT sector FROM estandares
                        WHERE empresa = :empresa ORDER BY sector'''),
                {"empresa": empresa}
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

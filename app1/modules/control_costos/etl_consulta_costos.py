# modules/control_costos/etl_consulta_costos.py
import pandas as pd
from sqlalchemy import text
from database.db import get_session


class EtlConsultaCostos:

    def obtener_empresas(self):
        """
        Devuelve lista de empresas unicas en la BD.
        """
        session = get_session()
        try:
            resultado = session.execute(
                text('SELECT DISTINCT "EMPRESA" FROM costos_semanales ORDER BY "EMPRESA"')
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_sectores(self, empresa):
        """
        Devuelve lista de sectores por empresa.
        """
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT "CENTRO DE PRODUCCION" 
                        FROM costos_semanales 
                        WHERE "EMPRESA" = :empresa
                        ORDER BY "CENTRO DE PRODUCCION"'''),
                {"empresa": empresa}
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_fechas_corte(self, empresa, sector):
        """
        Devuelve lista de fechas de corte por empresa y sector.
        """
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT "FECHA CORTE"
                        FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        AND "CENTRO DE PRODUCCION" = :sector
                        ORDER BY "FECHA CORTE" DESC'''),
                {"empresa": empresa, "sector": sector}
            ).fetchall()
            #return [r[0] for r in resultado if r[0]]
            return [str(r[0])[:10] for r in resultado if r[0]]
        finally:
            session.close()

    def consultar_registros(self, empresa, sector, fecha_corte):
        """
        Devuelve todos los registros filtrados por empresa, sector y fecha de corte.
        """
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT * FROM costos_semanales
                         WHERE "EMPRESA" = :empresa
                         AND "CENTRO DE PRODUCCION" = :sector
                         AND "FECHA CORTE" LIKE :fecha_corte || '%'
                         ORDER BY "CORRIDA",
                         CASE WHEN "CENTRO DE COSTO" = 'Total Lote' THEN 1 ELSE 0 END,
                         "id"'''),#"FECHA SIEMBRA"
                {"empresa": empresa, "sector": sector, "fecha_corte": fecha_corte}
            ).fetchall()
            if resultado:
                cols = session.execute(
                    text('PRAGMA table_info(costos_semanales)')
                ).fetchall()
                nombres = [c[1] for c in cols]
                return pd.DataFrame(resultado, columns=nombres)
            return pd.DataFrame()
        finally:
            session.close()
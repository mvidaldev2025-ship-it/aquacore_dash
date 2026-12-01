# modules/control_costos/etl_analisis_costos.py
import pandas as pd
from sqlalchemy import text
from database.db import get_session


class EtlAnalisisCostos:

    def obtener_empresas(self):
        session = get_session()
        try:
            resultado = session.execute(
                text('SELECT DISTINCT "EMPRESA" FROM costos_semanales ORDER BY "EMPRESA"')
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_sectores(self, empresa):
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
            return [str(r[0])[:10] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_corridas(self, empresa, sector, fecha_corte):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT "CORRIDA"
                        FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        AND "CENTRO DE PRODUCCION" = :sector
                        AND "FECHA CORTE" LIKE :fecha_corte || '%'
                        ORDER BY "CORRIDA"'''),
                {"empresa": empresa, "sector": sector, "fecha_corte": fecha_corte}
            ).fetchall()
            return [r[0] for r in resultado if r[0]]
        finally:
            session.close()

    def obtener_piscinas(self, empresa, sector, fecha_corte, corrida):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT DISTINCT "CENTRO DE COSTO"
                        FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        AND "CENTRO DE PRODUCCION" = :sector
                        AND "FECHA CORTE" LIKE :fecha_corte || '%'
                        AND "CORRIDA" = :corrida
                        ORDER BY "CENTRO DE COSTO"'''),
                {"empresa": empresa, "sector": sector,
                 "fecha_corte": fecha_corte, "corrida": corrida}
            ).fetchall()
            piscinas = [r[0] for r in resultado if r[0]]
            # Total Lote siempre primero (default)
            if "Total Lote" in piscinas:
                piscinas.remove("Total Lote")
                piscinas = ["Total Lote"] + piscinas
            return piscinas
        finally:
            session.close()

    def consultar_registro(self, empresa, sector, fecha_corte, corrida, piscina):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT * FROM costos_semanales
                        WHERE "EMPRESA" = :empresa
                        AND "CENTRO DE PRODUCCION" = :sector
                        AND "FECHA CORTE" LIKE :fecha_corte || '%'
                        AND "CORRIDA" = :corrida
                        AND "CENTRO DE COSTO" = :piscina'''),
                {"empresa": empresa, "sector": sector,
                 "fecha_corte": fecha_corte, "corrida": corrida,
                 "piscina": piscina}
            ).fetchone()
            if resultado:
                cols = session.execute(
                    text('PRAGMA table_info(costos_semanales)')
                ).fetchall()
                nombres = [c[1] for c in cols]
                return dict(zip(nombres, resultado))
            return {}
        finally:
            session.close()

    def obtener_estandares(self, empresa, sector):
        session = get_session()
        try:
            resultado = session.execute(
                text('''SELECT item, direccion, valor
                        FROM estandares
                        WHERE empresa = :empresa
                        AND sector = :sector
                        ORDER BY fecha_vigencia DESC'''),
                {"empresa": empresa, "sector": sector}
            ).fetchall()
            # Solo el mas reciente por item
            vistos = set()
            estandares = {}
            for item, direccion, valor in resultado:
                if item not in vistos:
                    estandares[item] = {"direccion": direccion, "valor": valor}
                    vistos.add(item)
            return estandares
        finally:
            session.close()
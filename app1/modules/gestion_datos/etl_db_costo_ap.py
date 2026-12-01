# modules/gestion_datos/etl_db_costo_ap.py
from database.db import get_session
from database.models_tablas import costo_ap_empresa


class EtlDbCostoAp:

    def obtener_todos(self):
        with get_session() as session:
            resultado = session.execute(
                costo_ap_empresa.select().order_by(
                    costo_ap_empresa.c.empresa.asc(),
                    costo_ap_empresa.c.sector.asc(),
                    costo_ap_empresa.c.fecha.desc()
                )
            ).fetchall()
            return [dict(r._mapping) for r in resultado]

    def obtener_por_id(self, id: int):
        with get_session() as session:
            resultado = session.execute(
                costo_ap_empresa.select()
                .where(costo_ap_empresa.c.id == id)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def obtener_vigente_empresa_sector(self, empresa: str, sector: str):
        with get_session() as session:
            resultado = session.execute(
                costo_ap_empresa.select()
                .where(costo_ap_empresa.c.empresa == empresa)
                .where(costo_ap_empresa.c.sector == sector)
                .order_by(costo_ap_empresa.c.fecha.desc())
                .limit(1)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(costo_ap_empresa.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                costo_ap_empresa.update()
                .where(costo_ap_empresa.c.id == id)
                .values(**datos)
            )
            session.commit()

    def borrar(self, id: int):
        with get_session() as session:
            session.execute(
                costo_ap_empresa.delete()
                .where(costo_ap_empresa.c.id == id)
            )
            session.commit()
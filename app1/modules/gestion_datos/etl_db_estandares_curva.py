# modules/gestion_datos/etl_db_estandares_curva.py
from database.db import get_session
from database.models_tablas import estandares_curva

class EtlDbEstandardesCurva:

    def obtener_todos(self):
        with get_session() as session:
            resultado = session.execute(
                estandares_curva.select().order_by(
                    estandares_curva.c.empresa.asc(),
                    estandares_curva.c.sector.asc(),
                    estandares_curva.c.fecha.desc()
                )
            ).fetchall()
            return [dict(r._mapping) for r in resultado]

    def obtener_por_id(self, id: int):
        with get_session() as session:
            resultado = session.execute(
                estandares_curva.select()
                .where(estandares_curva.c.id == id)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def obtener_vigente(self):
        with get_session() as session:
            resultado = session.execute(
                estandares_curva.select()
                .order_by(estandares_curva.c.fecha.desc())
                .limit(1)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def obtener_vigente_empresa_sector(self, empresa: str, sector: str):
        with get_session() as session:
            resultado = session.execute(
                estandares_curva.select()
                .where(estandares_curva.c.empresa == empresa)
                .where(estandares_curva.c.sector == sector)
                .order_by(estandares_curva.c.fecha.desc())
                .limit(1)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(estandares_curva.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                estandares_curva.update()
                .where(estandares_curva.c.id == id)
                .values(**datos)
            )
            session.commit()

    def borrar(self, id: int):
        with get_session() as session:
            session.execute(
                estandares_curva.delete()
                .where(estandares_curva.c.id == id)
            )
            session.commit()
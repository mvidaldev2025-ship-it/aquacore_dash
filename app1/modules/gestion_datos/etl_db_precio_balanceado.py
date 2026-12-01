# modules/gestion_datos/etl_db_precio_balanceado.py
from database.db import get_session
from database.models_tablas import precio_balanceado


class EtlDbPrecioBalanceado:

    def obtener_todos(self):
        with get_session() as session:
            resultado = session.execute(
                precio_balanceado.select().order_by(
                    precio_balanceado.c.proveedor.asc(),
                    precio_balanceado.c.fecha.desc()
                )
            ).fetchall()
            return [dict(r._mapping) for r in resultado]

    def obtener_por_id(self, id: int):
        with get_session() as session:
            resultado = session.execute(
                precio_balanceado.select()
                .where(precio_balanceado.c.id == id)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def obtener_vigente(self):
        with get_session() as session:
            resultado = session.execute(
                precio_balanceado.select()
                .order_by(precio_balanceado.c.fecha.desc())
                .limit(1)
            ).fetchone()
            return dict(resultado._mapping) if resultado else None

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(precio_balanceado.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                precio_balanceado.update()
                .where(precio_balanceado.c.id == id)
                .values(**datos)
            )
            session.commit()

    def borrar(self, id: int):
        with get_session() as session:
            session.execute(
                precio_balanceado.delete()
                .where(precio_balanceado.c.id == id)
            )
            session.commit()
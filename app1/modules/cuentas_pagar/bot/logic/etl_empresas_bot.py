from database.db import get_session
from database.models_tablas import empresas_bot


class EtlEmpresasBot:

    def obtener_todos(self):
        with get_session() as session:
            r = session.execute(
                empresas_bot.select().order_by(empresas_bot.c.nombre.asc())
            ).fetchall()
            return [dict(x._mapping) for x in r]

    def obtener_por_id(self, id: int):
        with get_session() as session:
            r = session.execute(
                empresas_bot.select()
                .where(empresas_bot.c.id == id)
            ).fetchone()
            return dict(r._mapping) if r else None

    def insertar(self, datos: dict):
        with get_session() as session:
            session.execute(empresas_bot.insert().values(**datos))
            session.commit()

    def actualizar(self, id: int, datos: dict):
        with get_session() as session:
            session.execute(
                empresas_bot.update()
                .where(empresas_bot.c.id == id)
                .values(**datos)
            )
            session.commit()

    def borrar(self, id: int):
        with get_session() as session:
            session.execute(
                empresas_bot.delete()
                .where(empresas_bot.c.id == id)
            )
            session.commit()